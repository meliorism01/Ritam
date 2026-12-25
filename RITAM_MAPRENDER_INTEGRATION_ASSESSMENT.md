# `Ritam-MapRender` Integration Assessment

**Audited Commit:** `b4ec27079985f99705b0c8b6dc42b63541e62085` (`origin/Ritam-MapRender`)  
**Verdict:** **PARTIALLY FUNCTIONAL — BLOCKED BY DEPENDENCIES** (also has critical `sentinel.py` NDVI math bug, overwritten root `README.md`, and zero React/Spring Boot integration)

---

## 1. Comparison with Existing RITAM Architecture

| Component | Existing RITAM (`main`) | `Ritam-MapRender` (`ritam/`) | Integration Assessment |
| :--- | :--- | :--- | :--- |
| **Backend & Auth** | Java 21 Spring Boot (`port 8000`), JWT, `org_id` multi-tenancy, PostgreSQL 18 + PostGIS 3.7 (`V1`–`V15`) | Standalone Python FastAPI (`port 8000`), no auth, global `%TEMP%/ritam_trees.csv` | **Conflict:** Port `8000` collision; lacks auth, DB persistence, and tenant isolation |
| **Frontend** | React 19 + Vite (`SpatialMap2D.jsx` Leaflet + `SpatialMap3D.jsx` `@maptiler/sdk`) | Single-file `ritam/static/index.html` (MapLibre GL `4.7.1`, no React) | **Worth adopting selectively:** Zero-key MapLibre GL + OpenFreeMap + AWS Terrarium terrain |
| **Sentinel-2 NDVI** | Copernicus CDSE in `backend-java` (blocked without CDSE creds) | Free Element84 STAC COG reader (`ritam/sentinel.py`) | **Worth adopting** into `ai/ritam-raster-service` **after fixing the `>= 04.00` negative-reflectance NDVI bug** |
| **Canopy / Tree Detection** | Detectree2 + NoData/cloud exclusion + Harris/NCC/RANSAC co-registration + RT-DETR + SAM 2.1 | Meta/WRI 1 m CHM `max_pool2d` (`canopy.py`) + unwired `deepforest` (`detect.py`) | **Keep RITAM's pipeline**; optionally add `canopy.py` as an exploratory layer with per-job storage |
| **Root `README.md`** | Full platform documentation | **Overwritten** with 10-line `ritam/` quickstart | **Do NOT merge `README.md` from `Ritam-MapRender`** |

---

## 2. Recommended Selective Porting Plan (Do Not Blindly Merge)

1. Never merge `README.md` or `ritam/app.py` as a replacement for `backend-java`.
2. Fix the `sentinel.py` baseline `04.00` offset clamp bug and port Element84 STAC NDVI into `ai/ritam-raster-service` as a credential-free fallback.
3. Port the unified MapLibre GL `4.7.1` + OpenFreeMap + AWS Terrarium + Esri/OSM layer style into a React component in `frontend/` wired to Spring Boot PostGIS project boundaries (with proper approval before touching protected map files).
