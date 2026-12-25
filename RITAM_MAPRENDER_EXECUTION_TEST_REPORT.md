# `Ritam-MapRender` Execution & Test Report

**Audit Date:** 2026-12-22  
**Isolated Server:** `uvicorn app:app --host 127.0.0.1 --port 8099` (Python `3.12.10` isolated `.venv`)

---

## 1. Endpoint Execution Results

| Endpoint / Check | Input | HTTP Status | Observed Result | Classification |
| :--- | :--- | :--- | :--- | :--- |
| `GET /` | None | `200` | Served `20,519` bytes (`ritam/static/index.html`) | **Successfully Tested** |
| `GET /openapi.json` | None | `200` | Registered routes: `/api/trees`, `/api/ortho`, `/api/change`, `/api/scan`, `/api/scan.csv`, `/api/ndvi` | **Successfully Tested** |
| `GET /api/ndvi` | `lat=32.726&lon=74.857&radius=2000` | `200` | Returned Sentinel-2 date `2026-12-17`, cloud `0.956412%`, **`mean: 11210.4697`** (**BUG**: invalid NDVI outside `[-1, 1]`) | **Tested — Bug Found** |
| `GET /api/scan` | `lat=32.726&lon=74.857&radius=500` | `200` | Streamed Meta/WRI CHM COG; `total: 1103`, `cells: 85`, `hist: 5`, `device: cpu` | **Successfully Tested** |
| `GET /api/scan.csv` | After `/api/scan` | `200` | Returned `29,959` bytes CSV from `%TEMP%/ritam_trees.csv` | **Successfully Tested** |
| `POST /api/ortho` | Synthetic 64x64 8-bit RGB GeoTIFF | `200` | Returned `url` (`data:image/png;base64,...`) and `corners` | **Successfully Tested (Synthetic)** |
| `POST /api/change` | Two synthetic 64x64 Red/NIR GeoTIFFs | `200` | Returned `1` GeoJSON loss polygon feature | **Successfully Tested (Synthetic)** |
| `POST /api/trees` | Synthetic 64x64 8-bit RGB GeoTIFF | **`500`** | `Internal Server Error` (`ModuleNotFoundError: No module named 'deepforest'`) | **FAIL (Missing Dependency)** |
| Browser Visual Render (`http://127.0.0.1:8099/`) | Chrome DevTools MCP | N/A | `DevToolsActivePort` not found (`ENOENT`) | **BLOCKED (Browser Tool)** |
