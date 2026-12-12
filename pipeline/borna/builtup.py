"""Plan 2026-12-12 step 1: built-up stretches (NVDB Tättbebyggt område), an estimate.

Romania publishes no open intravilan boundaries, so the stretches are estimated from OSM:
  - ways tagged maxspeed:type / source:maxspeed = RO:urban (the 50 km/h urban default) are
    built-up, RO:rural / RO:trunk / RO:motorway are not: tags win over areas;
  - elsewhere, the centreline sampled every STEP_M is built-up inside a settlement area
    (landuse=residential, or a village/hamlet/suburb polygon up to MAX_PLACE_KM2: bigger place
    polygons are whole administrative areas, not the built-up part).
Gaps up to CLOSE_M are closed (a field between two rows of houses), stretches shorter than
MIN_M dropped. Motorways and expressways (A, DX) never pass through a built-up area in law.

Each stretch becomes an attribute_event of type 'built_up' whose value is the nearest locality
(OSM place node within NAME_M of its middle), or '-' when none is near. Called from
`make attributes` after the OSM values (it reads their maxspeed:type tags through the ways).
"""

import numpy as np
import shapely
from shapely import wkb

from borna.attributes import ON_ROAD_M, place
from borna.config import CRS_METRIC
from borna.curves import _pieces

STEP_M = 20.0
CLOSE_M = 300.0
MIN_M = 200.0
MAX_PLACE_KM2 = 20.0
NAME_M = 3000.0
URBAN = ("RO:urban", "RO:ubran", "RO:ubrna")       # typos as found in OSM
RURAL = ("RO:rural", "RO:trunk", "RO:motorway")
NO_BUILT_UP = ("A", "DX")


def stretches(inside: np.ndarray, km: np.ndarray) -> list[tuple[float, float]]:
    """km ranges where `inside` holds, small gaps closed and short pieces dropped."""
    out: list[list[float]] = []
    i, n = 0, len(inside)
    while i < n:
        if not inside[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and inside[j + 1]:
            j += 1
        f, t = float(km[max(i - 1, 0)] + km[i]) / 2, float(km[j] + km[min(j + 1, n - 1)]) / 2
        if out and abs(f - out[-1][1]) * 1000 <= CLOSE_M:
            out[-1][1] = t
        else:
            out.append([f, t])
        i = j + 1
    return [(f, t) for f, t in out if abs(t - f) * 1000 >= MIN_M]


def _tagged(conn, roads, by_key) -> dict[int, list[tuple[float, float, bool]]]:
    """Per road: (km_a, km_b, is_urban) for every way with an urban/rural speed-type tag."""
    out: dict[int, list] = {}
    for ref, counties, g, kind in conn.execute(f"""
            SELECT x.ref,
                   ARRAY(SELECT c.county FROM borna.osm_way_county c WHERE c.osm_id = w.osm_id),
                   ST_AsBinary(ST_Transform(w.geom, {CRS_METRIC})),
                   coalesce(w.tags->>'maxspeed:type', w.tags->>'source:maxspeed')
            FROM borna.osm_way_ref x JOIN raw.osm_roads w USING (osm_id)
            WHERE right(w.highway, 5) <> '_link'
              AND coalesce(w.tags->>'maxspeed:type', w.tags->>'source:maxspeed') = ANY(%s)""",
            (list(URBAN + RURAL),)):
        line = wkb.loads(bytes(g))
        for key in [(ref, None)] + [(ref, c) for c in counties]:
            rid = by_key.get(key)
            if rid is not None and (km := place(roads[rid], line, ON_ROAD_M)) is not None:
                out.setdefault(rid, []).append((min(km), max(km), kind in URBAN))
    return out


def load_settlements(conn):
    (g,) = conn.execute(f"""
        SELECT ST_AsBinary(ST_Union(ST_MakeValid(ST_Transform(geom, {CRS_METRIC}))))
        FROM raw.osm_settlements
        WHERE kind = 'residential'
           OR (kind IN ('village', 'hamlet', 'suburb')
               AND ST_Area(geom::geography) <= {MAX_PLACE_KM2 * 1e6})""").fetchone()
    area = wkb.loads(bytes(g))
    shapely.prepare(area)
    return area


def built_up_rows(roads, category: dict, tagged: dict, area) -> list[tuple]:
    """(road_id, km_from, km_to, midpoint x, y) for every built-up stretch."""
    rows = []
    for rid, road in roads.items():
        if category.get(rid) in NO_BUILT_UP:
            continue
        tags = tagged.get(rid, [])
        for xy, km in _pieces(road.segs):
            line = shapely.LineString(xy)
            s = np.arange(0.0, line.length + STEP_M / 2, STEP_M)
            pts = shapely.get_coordinates(shapely.line_interpolate_point(line, s))
            d = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
            km_s = np.interp(s, d, km)
            inside = shapely.contains_xy(area, pts[:, 0], pts[:, 1])
            for a, b, urban in tags:  # tags win over areas
                inside[(km_s >= a) & (km_s <= b)] = urban
            for f, t in stretches(inside, km_s):
                x, y = pts[int(np.argmin(np.abs(km_s - (f + t) / 2)))]
                rows.append((rid, min(f, t), max(f, t), float(x), float(y)))
    return rows


def built_up_events(conn, manifest: dict, roads, by_key) -> None:
    category = dict(conn.execute("SELECT road_id, category FROM borna.road").fetchall())
    rows = built_up_rows(roads, category, _tagged(conn, roads, by_key), load_settlements(conn))
    conn.execute("CREATE TEMP TABLE bu (road_id int, f numeric, t numeric, x float8, y float8)")
    with conn.cursor().copy("COPY bu FROM STDIN") as copy:
        for row in rows:
            copy.write_row(row)
    conn.execute(f"""
        CREATE TEMP TABLE pl AS SELECT name, ST_Transform(geom, {CRS_METRIC}) AS g
        FROM raw.osm_places WHERE place IN ('city', 'town', 'village', 'hamlet', 'suburb')""")
    conn.execute("CREATE INDEX ON pl USING gist (g)")
    conn.execute("DELETE FROM borna.attribute_event WHERE source_id = 'osm' AND type = 'built_up'")
    conn.execute(f"""
        INSERT INTO borna.attribute_event
            (road_id, km_from, km_to, type, value, source_id, source_date, licence)
        SELECT bu.road_id, round(bu.f, 3), round(bu.t, 3), 'built_up', coalesce(p.name, '-'),
               'osm', %s, %s
        FROM bu LEFT JOIN LATERAL (
            SELECT pl.name FROM pl
            WHERE ST_DWithin(pl.g, ST_SetSRID(ST_MakePoint(bu.x, bu.y), {CRS_METRIC}), {NAME_M})
            ORDER BY pl.g <-> ST_SetSRID(ST_MakePoint(bu.x, bu.y), {CRS_METRIC})
            LIMIT 1) p ON true
        WHERE bu.t > bu.f""", (manifest["version"], manifest["licence"]))
    conn.execute("DROP TABLE bu, pl")
    print(f"attributes: built_up: {len(rows):,} stretches (estimate)")
