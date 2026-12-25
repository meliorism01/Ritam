# `Ritam-MapRender` Branch Audit Report

**Audit Date:** 2026-12-22 (22:37 IST)  
**Remote Repository:** `https://github.com/meliorism01/Ritam.git` (`origin`)  
**Target Branch:** `origin/Ritam-MapRender`  
**Base Branch:** `origin/main`  
**Mode:** Read-Only Technical Audit (No merge, no checkout, no file modifications, no push)

---

## 1. Git Verification & Branch Comparison

| Item | Observed Value |
| :--- | :--- |
| **Configured `origin`** | `https://github.com/meliorism01/Ritam.git` (fetch & push) |
| **Previous Inspected `Ritam-MapRender` HEAD** | `e7b2f25625bd787c80a947fc8636ca33c5d961d1` (`e7b2f25`) |
| **Latest `origin/Ritam-MapRender` HEAD** | `b4ec27079985f99705b0c8b6dc42b63541e62085` (`b4ec270`) |
| **Author / Date / Message** | `Tanveer_Manhas` \| `2026-12-22 22:15:06 +0530` \| `Add RITAM map renderer project` |
| **Latest `origin/main` HEAD** | `fb08c8fa6bed49cdeaf02b6332b80a392d017988` (`2026-12-22 13:46:46 +0530` \| `demi_god69` \| `Add files via upload`) |
| **Already Present in `main`?** | **No** — neither new commit on `Ritam-MapRender` is in `origin/main`. |

### Commits Added Since `e7b2f25` (`git log --oneline e7b2f25..origin/Ritam-MapRender`)
1. `3725133` — `Add files via upload`
2. `b4ec270` — `Add RITAM map renderer project`

### Files Changed Since `e7b2f25` (`git diff --name-status e7b2f25..origin/Ritam-MapRender`)
| Status | Path | Category |
| :--- | :--- | :--- |
| `M` | `README.md` | **Conflict / Regression** (overwrote 203-line platform README with a 10-line quickstart) |
| `A` | `ritam/.env.example` | Configuration template (`BHUVAN_KEY`, `BHUVAN_TILE_URL` — currently unused in code) |
| `A` | `ritam/README.md` | Standalone setup instructions |
| `A` | `ritam/app.py` | Standalone FastAPI server + static mount |
| `A` | `ritam/canopy.py` | Meta/WRI 1 m Canopy Height Map tree-top estimator (PyTorch GPU/CPU) |
| `A` | `ritam/detect.py` | DeepForest (`weecology/deepforest-tree`) + GeoTIFF NDVI loss helper |
| `A` | `ritam/requirements.txt` | Python dependencies (`fastapi`, `uvicorn`, `rasterio`, `numpy`, `shapely`, `pyproj`, `certifi`, `torch`, `python-multipart`) |
| `A` | `ritam/sentinel.py` | Free AWS Element84 STAC Sentinel-2 L2A NDVI overlay generator |
| `A` | `ritam/static/index.html` | Single-file MapLibre GL JS `4.7.1` 2D/3D map UI (184 lines) |

---

## 2. Architecture of the New `ritam/` Map Renderer

The teammate built a **standalone Python FastAPI + vanilla MapLibre GL JS `4.7.1` prototype** under `ritam/`, completely independent of `frontend/` (React 19 + Vite) and `backend-java/` (Spring Boot + PostGIS):

- **Map Engine (`ritam/static/index.html`):** Single MapLibre GL JS `4.7.1` canvas supporting 2D (`pitch: 0`) and 3D (`pitch: 55`, `maxPitch: 78`, extruded 3D buildings, 3D tree trunks/crowns, and AWS Terrarium `raster-dem` terrain with `EX=1.4`).
- **Basemaps & Geospatial Overlays:**
  - **Esri World Imagery** (`server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/...`, maxzoom 18) — no API key required.
  - **OpenStreetMap Raster** (`tile.openstreetmap.org`, maxzoom 19) — no API key required.
  - **OpenFreeMap Vector Tiles** (`tiles.openfreemap.org/planet`) for admin borders, roads, 3D buildings, and labels — no API key required.
  - **AWS Elevation Tiles** (`s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{y}/{x}.png`) for 3D terrain DEM.
  - **Nominatim** (`nominatim.openstreetmap.org/search`) for geocoding search.
  - **Overpass API** (`overpass-api.de/api/interpreter`) for live OSM trees, buildings, water, amenities, and power infrastructure inside the scan circle.
  - **Open-Meteo** (`api.open-meteo.com/v1/forecast`) for 24h relative humidity & soil moisture sparkline.
- **Sentinel-2 Analytical Overlay (`ritam/sentinel.py`):**
  - Queries the free **Element84 Earth Search STAC v1 API** (`https://earth-search.aws.element84.com/v1/search`, `sentinel-2-l2a`, `< 20%` cloud cover, last 120 days).
  - Reads COG `red` (B04) and `nir` (B08) windows directly via `rasterio`, applies the Sentinel-2 Processing Baseline `04.00` radiometric offset (`-0.1`), computes NDVI, renders a 4-band RGBA PNG (`data:image/png;base64,...`) with bounding corners in `EPSG:4326`, and displays it as a MapLibre `image` source (`GET /api/ndvi`).
  - **Advantage:** Requires **zero Copernicus CDSE credentials** for public L2A NDVI visualization.
- **Canopy Height Tree Estimation (`ritam/canopy.py`):**
  - Streams Meta/WRI 1 m Global Canopy Height Map tiles (`dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/{quadkey}.tif`) via GDAL `/vsicurl/`, runs PyTorch `max_pool2d` local-maxima detection (`cuda` or `cpu`), and returns tree coordinates, height histogram, density grid, and CSV export (`GET /api/scan`, `GET /api/scan.csv`).
- **Uploaded GeoTIFF Endpoints (`ritam/app.py`, `ritam/detect.py`):**
  - `POST /api/trees` (`deepforest`), `POST /api/ortho` (reprojects 8-bit RGB GeoTIFF to `EPSG:3857` PNG overlay), `POST /api/change` (two-date Red/NIR GeoTIFF NDVI drop). *(None of these three endpoints are wired into `ritam/static/index.html`.)*

---

## 3. Comparison Against Existing RITAM Map System

| Capability | Existing RITAM (`frontend/` + `backend-java/`) | `origin/Ritam-MapRender` (`ritam/`) | Assessment |
| :--- | :--- | :--- | :--- |
| **Map Engine** | Split Leaflet (`SpatialMap2D.jsx`) + `@maptiler/sdk` (`SpatialMap3D.jsx`) | Unified MapLibre GL `4.7.1` (`2D` + `3D` in one canvas) | **`Ritam-MapRender` is cleaner** (no 2D/3D dual-engine state split) |
| **Basemap API Keys** | Requires `VITE_MAPTILER_API_KEY` | Zero-key Esri + OSM + OpenFreeMap + AWS Terrarium | **`Ritam-MapRender` is simpler for dev/demo** (verify Esri/OSM commercial terms for prod) |
| **Sentinel-2 NDVI** | Copernicus CDSE in `backend-java` (currently blocked without creds) | Free Element84 STAC COG windowing (`ritam/sentinel.py`) | **`Ritam-MapRender` is immediately runnable** without CDSE creds |
| **Canopy Height / 3D Trees** | Not present | Meta/WRI 1 m CHM `/vsicurl/` + 3D extruded crowns (`canopy.py`) | **Genuinely new** capability (note: 1 m CHM is an AI estimate, not ground truth) |
| **PostGIS & Multi-Tenancy** | Full PostgreSQL 18 + PostGIS 3.7 (`V1`–`V15`), JWT, `org_id` isolation | None (in-memory + `/tmp/ritam_trees.csv`, no auth) | **Existing RITAM is far ahead** |
| **Tree Crown & Compliance** | Detectree2 pipeline + NoData/cloud exclusion + Harris/NCC/RANSAC co-registration + Phase 1–10 compliance | Unwired `deepforest` stub + 2-band NDVI diff | **Existing RITAM is far ahead** |

---

## 4. Integration Issues, Bugs & Risks Identified

1. **Destructive Root `README.md` Overwrite:** `Ritam-MapRender` replaces the root `README.md` (203 lines) with a 10-line quickstart for `ritam/`. Merging as-is would erase all platform documentation.
2. **Not Integrated with React Frontend or Spring Boot Backend:** `ritam/` is a standalone port-`8000` FastAPI app (`uvicorn app:app`), colliding directly with `backend-java` on port `8000`, with no React component integration, no JWT auth, and no PostGIS project boundary integration.
3. **Missing `deepforest` Dependency:** `ritam/detect.py` imports `from deepforest import main`, but `deepforest` is **omitted** from `ritam/requirements.txt` (`/api/trees` will raise `ModuleNotFoundError`).
4. **Multi-User Race Condition in `canopy.py`:** Writes to a single global temp path (`tempfile.gettempdir()/ritam_trees.csv`), breaking concurrency and tenant isolation.
5. **Unbounded File Uploads & Unused Code:** `ritam/app.py` streams uploaded GeoTIFFs without a file-size cap; `/api/trees`, `/api/ortho`, `/api/change` are unused by `static/index.html`; `ritam/.env.example` (`BHUVAN_KEY`, `BHUVAN_TILE_URL`) is unused by any Python file.
6. **External Service & Attribution Constraints:** Direct browser requests to `overpass-api.de`, `nominatim.openstreetmap.org`, `server.arcgisonline.com`, and `tiles.openfreemap.org` are subject to public rate limits and attribution/commercial-use terms.

---

## 5. Verdict & Recommended Integration Path

**Verdict:** **NEW WORK FOUND — INTEGRATION ISSUES IDENTIFIED**

- **Supporting Hashes:** `origin/Ritam-MapRender` = `b4ec27079985f99705b0c8b6dc42b63541e62085` (commits `3725133` and `b4ec270` on top of `e7b2f25625bd787c80a947fc8636ca33c5d961d1`); `origin/main` = `fb08c8fa6bed49cdeaf02b6332b80a392d017988`.
- **Recommendation (Do NOT Blindly Merge):**
  1. **Reject** the root `README.md` overwrite.
  2. **Selectively port** the high-value pieces into RITAM's existing architecture:
     - Port `ritam/sentinel.py` (Element84 STAC free Sentinel-2 L2A NDVI fallback) into `ai/ritam-raster-service` so Sentinel-2 NDVI works even when Copernicus CDSE credentials are absent.
     - Port the unified MapLibre GL `4.7.1` + OpenFreeMap + AWS Terrarium + Esri/OSM layer config into `frontend/` (`SpatialMap*.jsx`), wired to authenticated Spring Boot PostGIS project boundaries instead of `ritam/static/index.html`.
     - Optionally expose `canopy.py` (Meta/WRI 1 m CHM) behind an authenticated `ai/ritam-vision-service` or `ai/ritam-raster-service` endpoint with per-job storage instead of a global temp CSV.
