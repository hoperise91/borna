"""Phase 4.7: point objects on the network (borna.point_object).

OSM nodes already imported into raw.osm_road_points, placed on the nearest Bornă road and its km:
  - level_crossing  railway=level_crossing (road × railway)
  - junction        highway=motorway_junction (exit number `ref`, name)
  - border          barrier=border_control (border crossing points)
  - toll            barrier=toll_booth
  - speed_camera    highway=speed_camera
  - bus_stop        highway=bus_stop, or a bus platform
  - limit           a node with maxheight/maxweight/maxaxleload (height restrictors, signs), and
                    the middle of every road way tagged with one (underpasses, weak bridges)
  - bridge, tunnel  one object per structure: the road's bridge/tunnel stretches (attribute
                    events, both carriageways together), named from bridge:name/tunnel:name or a
                    way name that says Pod/Viaduct/Tunel; km from–to and length
  - ferry           both ends of an OSM route=ferry way (raw.osm_ferries) within FERRY_NEAR_M of a
                    road: a terminal on that road, named after the crossing

A node is kept when a road's centreline passes within ON_ROAD_M; when several roads do (a level
crossing at a junction), the most important category wins. Every object keeps source, date and
licence. Run after `make lrs`; re-running replaces the OSM objects.
"""

import json
import sys

import psycopg
from shapely import wkb

from borna import sources
from borna.attributes import load_roads, place
from borna.config import CRS_METRIC, PG_DSN

ON_ROAD_M = 30
FERRY_NEAR_M = 300  # a ferry's landing to the road it serves (ramps and quays are mapped apart)
# Only crossings that carry vehicles belong to the road network: tagged for motor vehicles, or
# named as a car ferry ("Bac …", "… ferry"); passenger boats (Vaporetto, Delta lines to Sulina
# and Sfântu Gheorghe, tourist boats) are tagged motor_vehicle/motorcar=no and stay out.
CAR_FERRY_SQL = """
    coalesce(f.tags->>'motor_vehicle', '') <> 'no' AND coalesce(f.tags->>'motorcar', '') <> 'no'
    AND ('yes' IN (f.tags->>'motor_vehicle', f.tags->>'motorcar', f.tags->>'hgv')
         OR f.name ~* '(^|\\s)(bac|ferry|ferryboat|eurobac)(\\s|$)')"""
KINDS = {  # raw.osm_road_points.kind -> point_object.type
    "level_crossing": "level_crossing",
    "motorway_junction": "junction",
    "border_control": "border",
    "toll_booth": "toll",
    "speed_camera": "speed_camera",
    "bus_stop": "bus_stop",
    "limit": "limit",
}
LIMIT_TAGS = ("maxheight", "maxweight", "maxaxleload")
STRUCTURE_NAME = r"(?i)\m(pod|podul|viaduct|viaductul|pasaj|pasajul|tunel|tunelul|bridge|tunnel)\M"
RANK = {c: i for i, c in enumerate(["A", "DX", "DN", "V", "DJ", "DC", "DP"])}


def point_at(road, km: float) -> tuple[float, float]:
    """Metric x, y of a km on the road (the segment that holds it)."""
    line, f, t = min(road.segs, key=lambda sg: 0 if min(sg[1], sg[2]) <= km <= max(sg[1], sg[2])
                     else min(abs(km - sg[1]), abs(km - sg[2])))
    frac = 0.0 if t == f else min(max((km - f) / (t - f), 0.0), 1.0)
    pt = line.interpolate(frac, normalized=True)
    return pt.x, pt.y


def structure_objects(conn, roads, by_key) -> list[tuple]:
    """One bridge or tunnel object per structure: (road_id, km, type, props, x, y)."""
    names: dict[tuple, list] = {}  # (road_id, type) -> [(km_a, km_b, name)]
    for ref, counties, g, typ, name in conn.execute(f"""
            SELECT x.ref,
                   ARRAY(SELECT c.county FROM borna.osm_way_county c WHERE c.osm_id = w.osm_id),
                   ST_AsBinary(ST_Transform(w.geom, {CRS_METRIC})),
                   CASE WHEN w.tunnel IS NOT NULL AND w.tunnel <> 'no' THEN 'tunnel' ELSE 'bridge' END,
                   coalesce(w.tags->>'bridge:name', w.tags->>'tunnel:name',
                            CASE WHEN w.name ~ %s THEN w.name END)
            FROM borna.osm_way_ref x JOIN raw.osm_roads w USING (osm_id)
            WHERE (coalesce(w.bridge, 'no') <> 'no' OR coalesce(w.tunnel, 'no') <> 'no')
              AND coalesce(w.tags->>'bridge:name', w.tags->>'tunnel:name',
                           CASE WHEN w.name ~ %s THEN w.name END) IS NOT NULL""",
            (STRUCTURE_NAME, STRUCTURE_NAME)):
        line = wkb.loads(bytes(g))
        for key in [(ref, None)] + [(ref, c) for c in counties]:
            rid = by_key.get(key)
            if rid is not None and (km := place(roads[rid], line, ON_ROAD_M)) is not None:
                names.setdefault((rid, typ), []).append((min(km), max(km), name))
    out = []
    for rid, typ, f, t, value in conn.execute("""
            WITH ev AS (
                SELECT road_id, type, km_from AS f, km_to AS t, value,
                       max(km_to) OVER (PARTITION BY road_id, type ORDER BY km_from, km_to
                                        ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS prev_t
                FROM borna.attribute_event WHERE type IN ('bridge', 'tunnel') AND source_id = 'osm'
            ), g AS (
                SELECT *, sum(CASE WHEN prev_t IS NULL OR f > prev_t THEN 1 ELSE 0 END)
                          OVER (PARTITION BY road_id, type ORDER BY f, t) AS grp FROM ev
            )
            SELECT road_id, type, min(f), max(t), mode() WITHIN GROUP (ORDER BY value)
            FROM g GROUP BY road_id, type, grp"""):
        if rid not in roads:
            continue
        f, t = float(f), float(t)
        name = next((n for a, b, n in names.get((rid, typ), []) if a < t and b > f), None)
        x, y = point_at(roads[rid], (f + t) / 2)
        props = {k: v for k, v in {"name": name, "km_to": round(t, 3),
                                   "length_m": round((t - f) * 1000),
                                   "kind": value if value not in ("yes", typ) else None}.items()
                 if v is not None}
        out.append((rid, round(f, 3), typ, props, x, y))
    return out


def limit_way_objects(conn, roads, by_key) -> list[tuple]:
    """A 'limit' object at the middle of every road way with a height, weight or axle limit."""
    out = []
    for osm_id, ref, counties, g, *values in conn.execute(f"""
            SELECT w.osm_id, x.ref,
                   ARRAY(SELECT c.county FROM borna.osm_way_county c WHERE c.osm_id = w.osm_id),
                   ST_AsBinary(ST_Transform(w.geom, {CRS_METRIC})),
                   {", ".join(f"w.tags->>'{t}'" for t in LIMIT_TAGS)}
            FROM borna.osm_way_ref x JOIN raw.osm_roads w USING (osm_id)
            WHERE right(w.highway, 5) <> '_link' AND w.tags ?| %s""", (list(LIMIT_TAGS),)):
        line = wkb.loads(bytes(g))
        for key in [(ref, None)] + [(ref, c) for c in counties]:
            rid = by_key.get(key)
            if rid is not None and (km := place(roads[rid], line, ON_ROAD_M)) is not None:
                mid = sum(km) / 2
                x, y = point_at(roads[rid], mid)
                props = {t: v for t, v in zip(LIMIT_TAGS, values) if v}
                props["osm_id"] = osm_id
                out.append((rid, round(mid, 3), "limit", props, x, y))
                break
    return out


def main() -> int:
    manifest = sources.read_manifest("osm")
    if not manifest:
        print("objects: no OSM download", file=sys.stderr)
        return 1
    with psycopg.connect(PG_DSN) as conn:
        roads, by_key = load_roads(conn)
        category = dict(conn.execute("SELECT road_id, category FROM borna.road").fetchall())
        rows, skipped = [], 0
        for osm_id, kind, ref, tags, g, cands in conn.execute(f"""
                SELECT p.osm_id, p.kind, p.ref, p.tags, ST_AsBinary(ST_Transform(p.geom, {CRS_METRIC})),
                       ARRAY(SELECT DISTINCT s.road_id FROM borna.road_segment s
                             -- index prefilter (0.0006° ≥ 46 m here), then the exact metric distance
                             WHERE s.geom && ST_Expand(p.geom, 0.0006)
                               AND ST_DWithin(ST_Transform(s.geom, {CRS_METRIC}),
                                              ST_Transform(p.geom, {CRS_METRIC}), {ON_ROAD_M}))
                FROM raw.osm_road_points p WHERE p.kind = ANY(%s)""", (list(KINDS),)):
            if not cands:
                skipped += 1
                continue
            pt = wkb.loads(bytes(g))
            best = min(cands, key=lambda rid: (RANK.get(category[rid], 9),
                                               roads[rid].measure(pt)[1]))
            km, _ = roads[best].measure(pt)
            props = {k: v for k, v in {
                "name": tags.get("name"), "ref": ref or tags.get("ref"), "osm_id": osm_id,
                "barrier": tags.get("crossing:barrier"), "operator": tags.get("operator"),
                **({"maxspeed": tags.get("maxspeed")} if kind == "speed_camera" else {}),
                **({t: tags.get(t) for t in LIMIT_TAGS} if kind == "limit" else {}),
            }.items() if v}
            rows.append((best, round(km, 3), KINDS[kind], json.dumps(props, ensure_ascii=False),
                         osm_id))
        # Ferry terminals: each end of a ferry route, on the nearest numbered road.
        has_ferries = conn.execute("SELECT to_regclass('raw.osm_ferries') IS NOT NULL").fetchone()[0]
        for osm_id, name, operator, end, g, cands in (conn.execute(f"""
                SELECT f.osm_id, f.name, f.tags->>'operator', e.n,
                       ST_AsBinary(ST_Transform(e.p, {CRS_METRIC})),
                       ARRAY(SELECT DISTINCT s.road_id FROM borna.road_segment s
                             WHERE s.geom && ST_Expand(e.p, 0.005)
                               AND ST_DWithin(ST_Transform(s.geom, {CRS_METRIC}),
                                              ST_Transform(e.p, {CRS_METRIC}), {FERRY_NEAR_M}))
                FROM raw.osm_ferries f
                CROSS JOIN LATERAL (VALUES (0, ST_StartPoint(f.geom)), (1, ST_EndPoint(f.geom))) e(n, p)
                WHERE {CAR_FERRY_SQL}
                """) if has_ferries else []):
            if not cands:
                continue
            pt = wkb.loads(bytes(g))
            best = min(cands, key=lambda rid: (RANK.get(category[rid], 9), roads[rid].measure(pt)[1]))
            km, _ = roads[best].measure(pt)
            props = {k: v for k, v in {"name": name, "operator": operator, "osm_id": osm_id}.items() if v}
            rows.append((best, round(km, 3), "ferry", json.dumps(props, ensure_ascii=False),
                         (osm_id, end)))
        structures = structure_objects(conn, roads, by_key)
        way_limits = limit_way_objects(conn, roads, by_key)
        conn.execute("DELETE FROM borna.point_object WHERE source_id = 'osm'")
        with conn.cursor() as cur:
            cur.executemany("""
                INSERT INTO borna.point_object (road_id, km, type, props, geom, source_id, source_date, licence)
                SELECT %s, %s, %s, %s::jsonb, p.geom, 'osm', %s, %s
                FROM raw.osm_road_points p WHERE p.osm_id = %s""",
                [(rid, km, typ, props, manifest["version"], manifest["licence"], ref)
                 for rid, km, typ, props, ref in rows if typ != "ferry"])
            # Ferry terminals sit at the route's end, not at an OSM node.
            cur.executemany("""
                INSERT INTO borna.point_object (road_id, km, type, props, geom, source_id, source_date, licence)
                SELECT %s, %s, 'ferry', %s::jsonb,
                       CASE WHEN %s = 0 THEN ST_StartPoint(f.geom) ELSE ST_EndPoint(f.geom) END,
                       'osm', %s, %s
                FROM raw.osm_ferries f WHERE f.osm_id = %s""",
                [(rid, km, props, ref[1], manifest["version"], manifest["licence"], ref[0])
                 for rid, km, typ, props, ref in rows if typ == "ferry"])
            # Structures and limits on ways sit at a point computed on the road's line.
            cur.executemany(f"""
                INSERT INTO borna.point_object (road_id, km, type, props, geom, source_id, source_date, licence)
                VALUES (%s, %s, %s, %s::jsonb,
                        ST_Transform(ST_SetSRID(ST_MakePoint(%s, %s), {CRS_METRIC}), 4326),
                        'osm', %s, %s)""",
                [(rid, km, typ, json.dumps(props, ensure_ascii=False), x, y,
                  manifest["version"], manifest["licence"])
                 for rid, km, typ, props, x, y in structures + way_limits])
        conn.commit()
        summary = conn.execute("""
            SELECT type, count(*), count(DISTINCT road_id) FROM borna.point_object
            WHERE source_id = 'osm' GROUP BY 1 ORDER BY 2 DESC""").fetchall()
    for typ, n, nroads in summary:
        print(f"objects: {typ:<15}{n:>7,} on {nroads:,} roads")
    print(f"objects: {skipped:,} nodes not within {ON_ROAD_M} m of a Bornă road (left out)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
