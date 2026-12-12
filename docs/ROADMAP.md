# Bornă — Romania's open road database
### Roadmap from idea to live portal (RO / EN)

> **Name:** **Bornă**, from *bornă kilometrică*, the kilometre post. Short, works in both languages, and it points at the core feature: finding any road position as "DN1 km 27+400".
> **Tagline:** *Baza de date deschisă a drumurilor din România* / *Romania's open road database*
> **Domain:** `borna.ro` is taken. Candidates to check on rotld.ro / your registrar, in order of preference:
> `bornakm.ro` · `borna-km.ro` · `bornarutiera.ro` · `harta-borna.ro` · `borna.eu` · `borna.app` · `borna.info`
> (`bornakm.ro` reads naturally as "bornă km" and is short to say aloud.)

**Status:** personal hobby project. Hosted on free tiers. Built **only from public Romanian and EU data first**. Formal data requests come last, only for gaps the public data can't fill.

---

## Progress (updated 2026-12-12)

**Phases 1–3 done: live at https://bornakm.ro since 2026-11-19.** NVDB-style batch 2 (Phase 4, item 8): ✅ curves (2026-11-22). Next session: built-up stretches, then gradient (Copernicus DEM, largest). Batch 1 is done except DRDP (on hold for an official source).

| Phase / step | Status | Notes |
|---|---|---|
| 1.1 Scaffold | ✅ | repo, PostGIS in Docker, Makefile, CLAUDE.md |
| 1.2 OSM + Overture | ✅ | Geofabrik extract, Overture transportation (bbox) |
| 1.3 HG 540/2000 register | ✅ | 9,012 rows from the consolidated annexes (08.09.2026); 132/143 official totals match, the rest are errors in the act itself |
| 1.4 TENtec / EuroRegionalMap | ⏸ | TENtec server down (retry); **Romania is not in the open EuroRegionalMap** |
| 1.5 Traffic (AADT) | ◐ | open AADT for the busiest roads (Directive 2002/49/CE data, data.gov.ro); full CESTRIN census is access-restricted → Phase 5 |
| 1.6 GISCO + INS | ✅ | NUTS/LAU boundaries, INS TRN139A road statistics 1990–2025 |
| 2 Linear referencing | ✅ | every register road matched to OSM, km calibrated (county borders, junctions, milestones); held-out milestones: median 12 m, 88% within 50 m |
| 2 Attributes | ✅ | surface, lanes, speed, width, bridges, tunnels, AADT on km ranges with source/date/licence |
| 2 QA | ✅ | `make qa`: register vs INS vs OSM per county, surfaces, gap report |
| 3 Portal | ✅ live | https://bornakm.ro (Cloudflare Pages, auto-deploy from GitHub `hoperise91/borna` main); data on R2 at https://data.bornakm.ro |
| 3 SEO | ✅ 2026-11-22 | prerendered road pages `/drum/<KEY>/` (all) + `/en/road/<KEY>/` (A/DX/DN/V/DJ), sitemap.xml (~10.7k URLs), robots.txt, JSON-LD, meta/hreflang |

**What the portal does now:** map with click/hover on roads, county → road browsing, search incl. `DN1 km 27+400`, road panel and road page (strip diagram, every value with its source), layer modes (category, surface, speed, traffic, width, administrator), background maps (light, dark, detailed, MapTiler terrain + satellite, none), road-type toggles, road-number labels, dashed sections under construction, data and about pages.

**Findings worth knowing:**
- HG 540's motorway list is outdated: A0, A7, A10, DX12 … are taken from OSM and labelled "not in HG 540/2000".
- Open motorway km cross-checked against 130km.ro (2026-11-19): A0, A1, A2, A3, A7, DX12 match. 130km.ro is used only as a check (private site, no reuse terms).
- HG 540 and INS disagree by up to 30% per county (communal roads especially); the portal should show both, labelled.
- OSM barely has road width (~200 tagged stretches): the width layer is mostly an estimate from lanes, labelled as such.

### Next steps
1. ~~Go live~~ ✅ 2026-11-19. Setup: domain bornakm.ro (registrar Nettissimo, DNS on Cloudflare); Pages project `borna` (`borna-6h1.pages.dev`; root `web`, `npm run build`, output `dist`, env `PUBLIC_DATA_URL`, `PUBLIC_MAPTILER_KEY`, `NODE_VERSION=24`); R2 bucket `borna-data` (EEUR) on `data.bornakm.ro`, CORS in `deploy/r2-cors.json` (paste into the dashboard when it changes); data upload `make deploy-data` (R2 keys in `.env`); MapTiler key allows bornakm.ro, www, borna-6h1.pages.dev; Cloudflare Web Analytics (cookieless). Code changes deploy on `git push`; data changes need `make tiles deploy-data`.
2. ~~Weekly automated refresh~~ ✅ 2026-11-19: GitHub Actions every Monday 03:00 UTC; first full run published (test run 10). Checks before publishing, weekly note as a GitHub issue (email), "Updates" list on `/date/`, watch on offline sources, "waiting for official data" list of OSM-only national roads. Servers that refuse CI (Geofabrik at times, legislatie.just.ro, sometimes data.gov.ro) fall back to copies in the private bucket `borna-raw`, refreshed weekly by the Mac helper (`make fetch-install`; skips hotspots/Low Data Mode). Owner wants the email every week for now; switch to notable-only later.
3. ~~Data-list redesign~~ ✅ 2026-11-19: hover shows the colouring's value only; top tabs replaced by one "Colorează: …" button; "Date în panou" list in the map panel (grouped, tick = shown in the road panel, circle = colours the map, remembered); road panel "La acest punct" with value + source · date per ticked type; strip follows the ticks. Point-object rows (bridges, level crossings, junctions…) arrive with batch 1.
- 2026-11-19, after review of the owner's private km-stone checkpoints: all 11 lie on Bornă's line (≤6 m), errors are along the km only — long gaps between fixed points (DN13E: 87 km, 600 m off at km 50) and vague county-road starts ("Sfântu Gheorghe – …"). Fix chosen (option b): the panel shows the distance to the nearest reference point next to the km quality (`lrs_road.controls_km`). The real cure is more OSM milestones; guide for adding them from Mapillary/KartaView (not Google Street View): https://claude.ai/artifact/Two1ADkDPjaj5PFk3gEofb
4. **NVDB-style attributes, batch 1** (Phase 4.7) ◐ 2026-11-19: ✅ E-roads (`eroad` on national roads), ✅ interchanges, level crossings, border crossings, tolls (`make objects`, map dots + "În apropiere" in the panel). ✅ ferries (car ferries only: 17 terminals on 11 roads, e.g. DN3 Ostrov km 127+389/128+780 vs HG 540's 127+573–128+800; passenger boats left out). **DRDP per DN: on hold**: CNAIR's subunits page lists the 8 DRDPs (incl. the newer DRDP Buzău) but not their counties/sections; secondary lists disagree on split counties (Alba, Gorj, Ialomița, Călărași). Needs each DRDP's own SDN list (their websites) or the current CNAIR act; don't publish a guessed mapping. Then gradient and curves (4.8).
5. Bridges/tunnels as point objects (Phase 4). No traffic-sign layer (owner, 2026-12-12). ~~"Report an error" link~~ ✅ 2026-11-22: contact@bornakm.ro (Cloudflare Email Routing → owner's Gmail; receive only, no "send as" yet), on `/despre/` and as a mailto with the road in the subject on every road page. ~~DN roads missing from HG 540~~ ✅ 2026-11-19: 36 national roads from OSM (incl. Centura Brașov, Făgăraș and Sfântu Gheorghe bypasses); review list in `data/out/lrs/osm_only.csv`; named bypasses (Centura/Varianta) also count at ≥1 km and when tagged secondary (Beclean, Brănești); county roads whose relation claims national-tagged ways for ≥50% of their official length give them up (DJ113 CV, DJ156 PH, DC35 IL) (A8/A13/DX6 under construction, Centura Beclean 1.5 km, Brănești bypass tagged secondary, …).
5b. **NVDB-style attributes, batch 2** (Phase 4.8) ◐ 2026-11-22: ✅ curves (*Kurvatur*), from Bornă's own centrelines, no downloads (`pipeline/borna/curves.py`, run by `make attributes`, ~80 s for the whole network, 211k curves). Heading over ±30 m (±60 m for radii over 200 m, so OSM node jitter on motorways doesn't read as curves); curve = same-way turn with R < 500 m, ≥ 20 m long, ≥ 10° (same-way stretches ≤ 30 m apart merged); none within 40 m of an OSM roundabout. Classes: hairpin R < 30 m *and* turn ≥ 135° (else very sharp), very sharp < 80, sharp < 200, moderate < 500 m. "Curbe" row in *Date în panou* (Drum group, off by default): "Curbă la dreapta, R ≈ 15 m (ac de păr)" or "Aliniament", plus a strip band (darker = tighter). Checked: DN7C hairpins sit on the Bâlea (km ~106–130) and Vidraru (km ~57–92) serpentines; DN11 Oituz 19 hairpins at km 77–86 (Bacău side); A1/A2 only a handful of moderate curves (Arad, Deva, A2 at Cernavodă R ≈ 180 m). DN1 km 145.8–146.7 north of Predeal: 4 hairpins, confirmed real by the owner (local knowledge). Radii are from OSM geometry: tight bends shorter than the 60 m window read slightly larger than they are.
6. Waiting on others (rechecked 2026-11-19: still down): ANCPI orthophoto (0.5 m), geoportal.ancpi.ro has no DNS record at all, so the service may have moved; TENtec, tentec.transport.ec.europa.eu answers 503 → EC "server temporarily unavailable" page; Phase 5 requests (CESTRIN traffic census, widths, bridge inventory).

### Plan (2026-12-12): next NVDB-style work, in order
**No traffic-sign layer** (owner, 2026-12-12): Mapillary sign detections may only fill gaps in attributes (speed limit, height/weight limits), never be shown as a layer of their own. Shared work with Szelvény is marked **(shared)**: build it once, as a module both pipelines can use (like `curves.py`).

1. ✅ 2026-12-12 **Built-up stretches** (*Tättbebyggt område*, `built_up`): `builtup.py` in `make attributes`. OSM `maxspeed:type` RO:urban/rural tags win; elsewhere settlement polygons (`landuse=residential`, village/hamlet/suburb polygons ≤ 20 km²; town/city polygons are whole UATs, left out), gaps ≤ 300 m closed, < 200 m dropped, never on A/DX. 16,184 stretches, ~40% of DN/DJ/DC km (Romania's long street villages). Named after the nearest OSM locality. Labelled **"estimate"** in the panel, strip and road page. GISCO LAU not used: UATs are whole communes, not built-up areas. DN1 check: Otopeni, Ciolpani, Comarnic, Sinaia–Bușteni, Predeal, Codlea, Făgăraș all found.
2. ✅ 2026-12-12 **Gradient** (*Lutning*) **(shared)**: `gradient.py`, `make gradient` (details in CLAUDE.md). 192k stretches; motorways 98 % < 5 %; DN7C Bâlea serpentines read ~10–11 % (hairpins), Vidraru cliffs needed a running median (DSM spikes). Pantă colour mode, row and strip band.
   - DEM: Copernicus GLO-30 (free; attribution "© DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the EU and ESA"). Download the tiles covering RO + HU once (~4–5 GB), cache on the Mac, **not** in git or R2. Fallback copy in the private raw bucket only if CI ever needs it (the DEM is static, so the weekly refresh just reuses the result).
   - Sample the height every 10–20 m along each centreline, smooth over ~100 m, gradient per stretch **and direction** (uphill arrow).
   - **Bridges, viaducts and tunnels:** interpolate the height linearly between their ends (the DEM shows the valley or the mountain, not the deck). Use the existing `bridge`/`tunnel` events.
   - Classes as NVDB: < 3 %, 3–5 %, 5–7 %, 7–10 %, > 10 %. Merge stretches < 50 m into their neighbours.
   - Web: "Colorează: Pantă" mode, row in *Date în panou* ("Pantă 6 % în urcare spre km crescător"), strip band on the road page. Note: "derived from a 30 m terrain model, about ±1 %; cuttings and embankments are smoothed".
   - Checks: DN7C Transfăgărășan (Bâlea and Vidraru serpentines), DN11 Oituz, DN1 Predeal, DN67C Transalpina; motorways should stay mostly < 4 %.
3. ✅ 2026-12-12 **Height profile on the road page** **(shared)**: `borna.road_profile`, chart under the strip with min/max and total climb. same samples, a small chart under the strip (height vs km, min/max, total climb both directions). Cheap once 2 exists; the most shareable feature.
4. ✅ 2026-12-12 (13,683 bridges, 108 tunnels; Tunelul Momaia 1,396 m, Podul Prieteniei 1,140 m) **Bridges and tunnels as point objects** (name, length, km from–to, clickable), from the existing events + OSM `bridge:name` / `tunnel:name`.
5. ◐ 2026-12-12 OSM part done (4,093 limit objects, maxheight/maxweight/maxaxleload events, "no data" wording); Mapillary gap-filling not started (needs an API token: owner's decision). **Height and weight limits** (*Höjdhinder*, *Bärighet*): OSM `maxheight`, `maxweight`, `maxaxleload` as point/stretch objects; Mapillary detections (CC BY-SA) only as a source to fill gaps in these values. Show "no data" rather than "no limit".
6. ✅ 2026-12-12 (331 speed cameras, 6,572 bus stops, `carriageway`='dual' on national roads) **Smaller layers, low effort:** speed cameras (OSM `highway=speed_camera`), bus stops (OSM), dual carriageways from OSM (`oneway` pairs on A/DX/DN).
7. ✅ 2026-12-12 Bornă side (`make sister`, 16 links) **Cross-links with Szelvény** at the RO–HU border crossings (Borș, Nădlac, Petea, Turnu, Urziceni, …): "continues as road 4 in Szelvény →".
8. **More OSM km posts** (Mapillary/KartaView guide), the real cure for long uncalibrated stretches (DN13E).
9. **Still waiting:** DRDP per DN (official source), TENtec, ANCPI orthophoto, Phase 5 requests.

**Search engines (2026-11-22):** Google Search Console (Domain property `bornakm.ro`, account adamjakab.28, verified by TXT `google-site-verification=…` on the apex) and Bing Webmaster Tools (verified by CNAME `35227671cf1c5b6b2de153e7ce774f86` → verify.bing.com, DNS only) both have `https://bornakm.ro/sitemap.xml`. Keep both DNS records or verification lapses. Also done 2026-11-22: contact address (Email Routing, MX/SPF/DKIM added by Cloudflare), Cloudflare Web Analytics beacon confirmed. 2026-11-23: cache rule shortened to edge 1 h / browser 10 min. Earlier: cache rule, billing alert, old R2 token deleted.

### Resuming
`make db-up` (PostGIS in Docker keeps all data) · `make web-dev` → http://localhost:4321.
Full rebuild after new data: `make download import register lrs attributes qa tiles` (~10 min). Secrets live in git-ignored files: `.env` (`ERM_TOKEN`), `web/.env` (`PUBLIC_MAPTILER_KEY`).

---

## 0. What we're building

**Goal:** an NVDB-style public portal for Romania. You can look up any road segment and see its official number and class, its owner/administrator, km chainage, surface, lanes, speed limit, AADT, bridges and works. Everything is downloadable and reachable through an API, in Romanian and English.

**Design principles**
1. **Linear referencing first.** Road number + km position is the "primary key" engineers think in. This is what separates Bornă from a pretty OSM map.
2. **Source and date on every value.** Never mix sources without labelling them.
3. **Static first, free hosting.** Pre-built vector tiles and downloads mean no server and no cost.
4. **Bilingual from day one.** Romanian is the default, with English one click away. Hungarian is an option later.

---

## 1. Setup (week 0)

| # | Step | You | Claude helps by |
|---|------|-----|-----------------|
| 1.1 | Pick and register the domain (list above) | Register (~€10/yr) | Checking alternatives, logo brief |
| 1.2 | Create a GitHub account/org and public repo `borna` (MIT for code) | Create account | Scaffolding the whole repo |
| 1.3 | Create a Cloudflare account (Pages + R2, free tier) | Sign up | Deploy config |
| 1.4 | Install the toolchain on your Mac (section 6) | Run the brew command | Troubleshooting |

---

## 2. Public data inventory: what we can use *without asking anyone*

### 2a. The surprise goldmine: the official road register is in the law
**HG 540/2000** (*încadrarea în categorii funcționale a drumurilor publice*) has annexes listing **every national, county (DJ) and communal (DC) road, county by county**. Each entry gives the road number, the route described by its start/end junctions, the **start and end km positions**, and the length. For example, a Suceava communal-road row reads *DC 15B, Brăiești (DN 2E) – gara Lucăcești – Măzănăești (DJ 209C), 0+000 to 2+078*.
- The annexes are amended by many later HGs. Examples: one HG changed the Tulcea county DJ annex (no. 2.38) and set the network's real length to 632.369 km; HG 782/2014 amended the communal-road annexes.
- **Why it matters:** this gives Bornă an *official* list of road numbers, routes and km ranges for DN, DJ and DC, which is exactly what calibrating the km system needs.
- **Licence:** official legislative texts are excluded from copyright under Romanian law (Legea 8/1996, art. 9), so we can reuse them freely. Cite the act.
- **Work:** parse the consolidated text (legislatie.just.ro, "forma consolidată") into a table, then apply the amending HGs that consolidation might have missed.

**Related public sources of the same kind**
- **Public-domain inventories:** the state inventory (HG 1705/2006 and its amendments) for DN sectors, and county council decisions (HCJ) with annexed DJ inventories. Mureș, for example, publishes an annex listing its county roads. Transfer decisions often give exact km and structures. One example lists a road sector of 12.426 km, two bridges at km 1+391 and km 6+089, and a culvert at km 11+434.
- **County regulations and decisions** published as PDFs on CJ websites (weight limits, works, km positions).

### 2b. Geometry and attributes

| Source | What it gives us | Access | Licence | Role |
|---|---|---|---|---|
| **OpenStreetMap** (Geofabrik `romania-latest.osm.pbf`) | Geometry of all roads; `ref` (A1, DN1, DJ103…), surface, lanes, maxspeed, bridges, tunnels, milestones | Daily download | ODbL (share-alike) | **Backbone** |
| **Overture Maps, transportation theme** | A global road network of segments and connectors, built from OSM and enhanced with other data, with speed limits, widths and access restrictions; GeoParquet download by bbox; stable segment IDs (GERS) | Free download | ODbL | Alternative backbone with **stable IDs**; compare with OSM |
| **TENtec (European Commission)** | TEN-T road sections with attributes: core/comprehensive network, corridors, road type, international and national road numbers, section length, status | Public ArcGIS REST service on webgate.ec.europa.eu | EC reuse policy (generally CC BY 4.0; confirm) | Official cross-check for the main network |
| **EuroRegionalMap** (EuroGeographics / Open Maps for Europe) | Topographic open data at 1:250 000 from the national mapping agencies (ANCPI for Romania), including roads with numbers | Download or WFS; access needs a free token | Open licence | Official cross-check of DN/DJ classification |
| **CESTRIN public web maps** (CNAIR) | AADT per national-road sector from the 2022 traffic census; projects, parking/service areas, road status | Public ArcGIS Online maps. Find the feature service URLs in the browser network tab | No licence stated. Publicly released public-sector data is arguably reusable under Legea 179/2022; publish **with attribution and a take-down-on-request policy** | AADT layer, projects |
| **Mapillary** | Street-level imagery and detected traffic signs (speed limits) | API | CC BY-SA | Speed-limit gap filling (later) |

### 2c. Boundaries and statistics

| Source | Use | Licence |
|---|---|---|
| **Eurostat GISCO**: NUTS and LAU (communes) | County/UAT tagging of every segment | Open (Eurostat reuse policy) |
| **ANCPI geoportal (INSPIRE)** | Official admin boundaries, WMS backdrop | Check each dataset |
| **INS Tempo Online, TRN139A** | Road lengths per county and category, split into modernised / light pavement / gravel / earth | Open | QA: compare our lengths and surfaces against official statistics |

---

## 3. Technical architecture

```
             ┌──────────────────── pipeline (GitHub Actions, free for public repos) ──────────────────┐
 OSM / Overture ─► osm2pgsql / duckdb ─┐
 HG 540 annexes ─► parser (PDF/HTML) ──┤
 TENtec / ERM   ─► ogr2ogr ────────────┼─► PostGIS ─► LRS build ─► exports:
 CESTRIN AADT   ─► ArcGIS REST fetch ──┤               (road+km)     • PMTiles (vector tiles)
 GISCO / INS    ─► loaders ────────────┘                             • GPKG / GeoJSON / Parquet per county
                                                                     • road-index JSON (search)
             └────────────────────────────────────────────────────────────────────────────────────────┘
                                          ▼
     Static site (Astro + MapLibre GL JS + PMTiles) ─► Cloudflare Pages (site) + R2 (tiles/downloads)
     /ro /en: map · road search · "DN1 km 27+400" lookup · road pages · downloads · API docs
```

**Free hosting:** Cloudflare Pages (free) + R2 free tier (~10 GB storage, no egress fees; Romania's tiles plus downloads should fit in a few GB) + GitHub Actions. **Running cost: €0 plus the domain.** Live queries later: `pg_featureserv` on a free Oracle Cloud "Always Free" VM. Free-tier limits change, so re-check them at sign-up.

**Stack:** PostgreSQL 16 + PostGIS 3, osm2pgsql (flex), DuckDB (Overture GeoParquet), GDAL, Python 3.12 (`geopandas`, `shapely`, `pdfplumber`), `tippecanoe` → PMTiles, Astro (built-in i18n) + MapLibre GL JS, Protomaps or OpenFreeMap basemap.
**CRS:** store in EPSG:4326; compute lengths and chainage in **EPSG:3844 (Stereo 70)**.

**Core data model (NVDB-like)**
```
road            (road_id, ref 'DJ103', category A|DX|DN|DJ|DC|street, county, route_desc,
                 km_from_official, km_to_official, length_official, legal_source)   ← from HG 540
road_segment    (seg_id, road_id, km_from, km_to, geom, length_m, sequence, km_quality)
attribute_event (event_id, road_id, km_from, km_to, type, value, source, source_date, licence)
                 -- surface | lanes | maxspeed | aadt | width | bridge | tunnel | works | ten_t
point_object    (obj_id, road_id, km, type, props, geom, source, source_date)
source          (source_id, name, url, licence, retrieved_at)
```

---

## 4. Phased plan

### Phase 1: Harvest all public data (weeks 1–3)
1. Repo scaffold: `pipeline/`, `web/`, `data/` (git-ignored), `docs/`, `Makefile`, `docker-compose.yml` (PostGIS).
2. **OSM import** (osm2pgsql flex, roads and road points only) plus a **Overture** download for the Romania bbox.
3. **HG 540/2000 register parser:** consolidated annexes → `road` table (DN + 41 counties' DJ + DC). Then a list of amending HGs and a diff against the consolidated text.
4. **TENtec** roads layer and **EuroRegionalMap** roads for Romania.
5. **CESTRIN AADT 2022** layer from its public feature service (snapshot, with date and attribution).
6. **GISCO** LAU/NUTS boundaries and **INS TRN139A** statistics.
7. Source registry (`source` table) filled in for everything above.

*Exit:* every source in a local PostGIS, each with licence and date.

### Phase 2: Build the reference network (weeks 3–5)
1. Normalise OSM `ref` (split "DN1;E60", classify, flag missing refs).
2. **Match each HG 540 road to geometry:** use the route endpoints (the junctions with other DN/DJ roads and the named localities) to pick and stitch OSM ways.
3. **Calibrate km:** official km_from/km_to from HG 540 at the ends, OSM milestones and CESTRIN sector boundaries as interior control points, interpolation in Stereo 70. Report `km_quality` per segment.
4. **Gap report:** HG 540 roads missing in OSM, OSM refs not in HG 540, and length differences above 5 %. This is also a useful contribution back to the OSM Romania community.
5. QA against INS lengths and surfaces per county; publish the differences.

*Exit:* "DN1 km 27.4" and "DJ103 km 5.2" resolve within ±50 m on a test set of ~30 known points.

### Phase 3: Portal MVP (weeks 5–8)
1. `tippecanoe` → `borna.pmtiles` (A/DN from z5, DJ from z9, DC/streets from z12).
2. Astro site, RO/EN:
   - `/` map with layer toggles (category, surface, speed, AADT, TEN-T)
   - `/drum/DJ103` road page: official route, length (official vs measured), counties, km strip diagram
   - `/cauta?q=DN1 km 27+400` position lookup
   - `/date` per-county downloads + changelog
   - `/despre` sources, licences, methodology, error reporting
3. Segment panel: value · source · date · licence for every attribute.
4. Mobile-friendly and accessible; cookieless analytics (Umami / Plausible free tier).
5. Deploy to Cloudflare Pages + R2.

*Exit:* public beta.

### Phase 4: Depth and community (weeks 8–12)
1. Weekly automated refresh (GitHub Actions) with a data changelog.
2. Read-only API: static JSON on R2 first, `pg_featureserv` on a free VM later.
3. Bridges/tunnels/level crossings from OSM + public HCJ/HG inventories.
4. Mapillary speed-limit signs where OSM lacks `maxspeed`.
5. Error reports → GitHub issues; fixes flow back to OSM.
6. Allies: the OSM Romania community, Code for Romania, Asociația Pro Infrastructură, university road departments.
7. **NVDB-style attributes from open data, batch 1** (small; new rows on the road page and point markers on the map, each with source/date/licence):
   - E-roads (*Europaväg*): OSM `network=e-road` route relations (30 in Romania), checked against the UNECE AGR list.
   - Interchanges (*Trafikplats*): OSM `motorway_junction` (436, with number and name), km on A/DX.
   - Level crossings (*Järnvägskorsning*): OSM, 9,609 already in `raw.osm_road_points`.
   - Border crossings and toll points: OSM, 146 + 23 already imported.
   - Ferries (*Färjeled*): OSM `route=ferry` (Danube crossings), linked to the roads they join.
   - Regional administrator: the CNAIR DRDP managing each DN, from CNAIR's published organisation.
8. **NVDB-style attributes, batch 2** (medium): gradient and height profile (*Lutning*) from Copernicus DEM GLO-30 (free, attribution) along each road; curves (*Kurvatur*) from our own geometry; built-up stretches (*Tättbebyggt område*) from GISCO LAU crossings + OSM `maxspeed:type=RO:urban`.
9. **Thin in OSM today, revisit with Mapillary** (open sign detections, CC BY-SA): one-way (46% of main roads tagged, 2026-11-19), lighting (10%), sidewalks (12%), weight/axle/height limits (≤2%), no-overtaking (0.3%). OSM `smoothness` is on 78% but is a mapper's judgement: show it only labelled as such, never as measured condition.
10. **Not open in Romania** (Phase 5 requests): full traffic census (CESTRIN), bridge inventory with load classes, winter maintenance classes, carriageway widths, accident locations (only county totals are public). TEN-T comes back with TENtec (on the weekly watch).

### Phase 5: Formal data requests (only for the remaining gaps)
Done only once Phases 1–4 have shown exactly what's missing. Likely candidates: BDTR attributes (width, pavement structure), the full bridge inventory, AADT for DJ roads, and the 2026 census results.
- Levers: Legea 544/2001 (answer within 10/30 days), Legea 179/2022 (open data), Reg. (EU) 2023/138 (High-Value Datasets, applicable since June 2024), Delegated Reg. (EU) 2022/670 (NAP static road data), INSPIRE.
- By then you'll have a live portal to show, which makes the request (and any partnership offer to CESTRIN) far more persuasive. Draft letter in Appendix A.

---

## 5. Licensing
- **Code:** MIT.
- **OSM/Overture-derived road layer:** **ODbL** (mandatory share-alike).
- **HG 540 register:** public (official acts); publish as a separate CSV.
- **Other official layers (TENtec, ERM, CESTRIN):** separate files under their original terms, credited.
- **Map attribution:** "© OpenStreetMap contributors (ODbL) · Overture Maps · CNAIR/CESTRIN · EuroGeographics · EC TENtec · Eurostat GISCO · Bornă".

---

## 6. Running this with Claude in the terminal (Claude Code)
1. Prerequisites: Docker Desktop, Homebrew, then
   `brew install gdal osm2pgsql tippecanoe node python@3.12 duckdb`
2. `mkdir borna && cd borna`, save this file as `docs/ROADMAP.md`, run `claude`.
3. First prompt:
   > Read docs/ROADMAP.md. Scaffold Phase 1 step 1: repo structure, docker-compose with PostGIS 16, a Makefile with targets `download`, `import`, `register`, `lrs`, `tiles`, `web-dev`, and a CLAUDE.md capturing the conventions (EPSG:3844 for lengths, source/date/licence on every attribute, RO default + EN, public data only). Stop after scaffolding and show me the tree.
4. Then one step at a time ("Do Phase 1 step 3, the HG 540 parser"), committing after each.
5. Keep `tests/lrs_checkpoints.csv` (road, km, lat, lon, note) under version control as the quality gate. Seed it with roads you know in Covasna.

---

## 7. Timeline

| Week | Milestone |
|---|---|
| 0 | Domain, accounts, toolchain |
| 1–3 | All public sources harvested (OSM, Overture, HG 540, TENtec, ERM, CESTRIN, GISCO, INS) |
| 3–5 | Official register matched to geometry; km lookup working; gap report |
| 5–8 | Bilingual public beta live, free hosting |
| 8–12 | Refresh automation, API, bridges, community |
| 12+ | Targeted data requests for the remaining gaps |

At ~6–10 h/week with Claude. The main risks are the HG 540 parsing (scanned or inconsistent annexes, scattered amendments) and the km calibration.

---

## 8. Risks

| Risk | Mitigation |
|---|---|
| HG 540 annexes outdated or inconsistent across amendments | Track the amending HGs; flag conflicts with OSM/INS; show "official as of <act>" |
| CESTRIN objects to republication | Attribution, a take-down-on-request policy, link-out fallback; formal licence request in Phase 5 |
| Weak OSM `ref` and milestone coverage | "Estimated chainage" flag; gap report shared with OSM RO |
| Scope creep | Phase gates; v1 = register + network + km + basic attributes |

---

## Appendix A — Draft data request (for Phase 5, not now)

> **Către:** Compania Națională de Administrare a Infrastructurii Rutiere S.A. — Centrul de Studii Tehnice Rutiere și Informatică (CESTRIN)
> **Subiect:** Solicitare de informații de interes public și de reutilizare a datelor (Legea nr. 544/2001 și Legea nr. 179/2022)
>
> Stimată doamnă / Stimate domn,
>
> În temeiul Legii nr. 544/2001 privind liberul acces la informațiile de interes public și al Legii nr. 179/2022 privind datele deschise și reutilizarea informațiilor din sectorul public, vă rog să-mi comunicați, în format electronic prelucrabil automat (de ex. GeoPackage, Shapefile, CSV), următoarele:
>
> 1. Rețeaua de drumuri naționale și autostrăzi, cu pozițiile kilometrice de început și sfârșit ale sectoarelor, așa cum sunt înregistrate în Baza de Date Tehnico-Rutieră (BDTR);
> 2. Intensitatea medie zilnică anuală (MZA) pe sectoare de drum, rezultată din Recensământul General de Circulație 2026, după finalizarea prelucrării;
> 3. Inventarul podurilor și pasajelor de pe drumurile naționale (identificator, drum, poziție kilometrică, lungime, an construcție, după caz);
> 4. Lista seturilor de date publicate sau planificate pentru publicare prin Punctul Național de Acces, conform Regulamentului delegat (UE) 2022/670.
>
> De asemenea, vă rog să precizați condițiile de reutilizare (licența) aplicabile datelor afișate în aplicațiile web-GIS publice ale CESTRIN, pe care le reutilizăm, cu atribuire, în portalul public și gratuit [domeniu].
>
> Doresc să primesc răspunsul în format electronic la adresa: [email].
>
> Cu stimă,
> [Nume], [data]

*Variant for county councils:* ask for the inventory of county and communal roads with surface type and administrator, and AADT where available.

---

## Appendix B — Next actions
See **Progress → Next steps** at the top. (Toolchain installed and Claude Code set up on 2026-11-18.)
