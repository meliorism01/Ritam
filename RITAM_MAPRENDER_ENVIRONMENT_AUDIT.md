# `Ritam-MapRender` Environment & Credential Audit

**Audited Commit:** `b4ec27079985f99705b0c8b6dc42b63541e62085` (`origin/Ritam-MapRender`)

---

## 1. Environment Variables & External Endpoints Matrix

| Variable / Endpoint | Used By | Mandatory? | Classification | Purpose & Source of Value |
| :--- | :--- | :--- | :--- | :--- |
| `BHUVAN_KEY` | `ritam/.env.example` only | **No** | **5. Unused / Obsolete** | Never referenced in `app.py`, `canopy.py`, `detect.py`, `sentinel.py`, or `static/index.html` |
| `BHUVAN_TILE_URL` | `ritam/.env.example` only | **No** | **5. Unused / Obsolete** | Commented out in `.env.example`; never read by any file in `ritam/` |
| `CURL_CA_BUNDLE` | `ritam/canopy.py` (`os.environ.setdefault`) | Auto-set | **4. App Configuration** | Automatically populated from `certifi.where()` for GDAL `/vsicurl/` HTTPS |
| Element84 Earth Search STAC (`https://earth-search.aws.element84.com/v1/search`) | `ritam/sentinel.py` | Runtime | **3. Public Endpoint (No Key)** | Free public Sentinel-2 L2A STAC & AWS COG access |
| Meta/WRI 1 m Canopy Height S3 (`https://dataforgood-fb-data.s3.amazonaws.com/...`) | `ritam/canopy.py` | Runtime | **3. Public Endpoint (No Key)** | Public AWS S3 COG canopy height tiles via `/vsicurl/` |
| Esri World Imagery (`server.arcgisonline.com`) | `ritam/static/index.html` | Runtime (UI) | **3. Public Endpoint (No Key)** | Satellite basemap tiles (subject to Esri Terms of Use / attribution) |
| OSM Raster & OpenFreeMap (`tile.openstreetmap.org`, `tiles.openfreemap.org`) | `ritam/static/index.html` | Runtime (UI) | **3. Public Endpoint (No Key)** | Street tiles, vector borders/roads, 3D buildings |
| AWS Elevation Terrarium (`s3.amazonaws.com/elevation-tiles-prod/...`) | `ritam/static/index.html` | Runtime (UI) | **3. Public Endpoint (No Key)** | 3D terrain DEM tiles |
| Overpass, Nominatim, OSRM, Open-Meteo | `ritam/static/index.html` | Runtime (UI) | **3. Public Endpoint (No Key)** | OSM object queries, geocoding, routing, weather sparkline |
| DeepForest weights (`weecology/deepforest-tree`) | `ritam/detect.py` | Only for `/api/trees` | **3. Public Model Download** | Auto-downloaded by `deepforest` on first call (requires internet + `deepforest` package) |

---

## 2. Verdict on `.env` & Credentials

**No `.env` file or private API credentials are required from the teammate to run the implemented features in `Ritam-MapRender`.** `BHUVAN_KEY` and `BHUVAN_TILE_URL` in `ritam/.env.example` are dead placeholders not wired into any code.
