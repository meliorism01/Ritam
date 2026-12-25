# `Ritam-MapRender` Dependency Audit

**Audited Commit:** `b4ec27079985f99705b0c8b6dc42b63541e62085` (`origin/Ritam-MapRender`)  
**Isolated Test Environment:** Temporary Python `3.12.10` `.venv` (not installed into existing RITAM environments)  
**`pip check` Status:** **PASS** (for `ritam/requirements.txt`)  
**Missing Runtime Dependency:** `deepforest` (imported by `ritam/detect.py`, omitted from `ritam/requirements.txt`)

---

## 1. Dependency Matrix

| Dependency | Declared / Required Version | Purpose | Installation Status | Issues / License / Notes |
| :--- | :--- | :--- | :--- | :--- |
| `fastapi` | Unpinned (`0.168.4` installed) | REST API & static file serving (`ritam/app.py`) | **Installed** | MIT; unpinned in `requirements.txt` |
| `uvicorn` | Unpinned (`0.58.0` installed) | ASGI server | **Installed** | BSD-3-Clause; unpinned |
| `python-multipart` | Unpinned (`0.0.37` installed) | Multipart GeoTIFF upload parsing | **Installed** | Apache-2.0 |
| `rasterio` | Unpinned (`1.5.2` installed) | COG `/vsicurl/` streaming, GeoTIFF I/O, `WarpedVRT`, PNG export | **Installed** | BSD-3-Clause; GDAL bundled in wheel on Windows |
| `numpy` | Unpinned (`2.5.5` installed) | Array math & NDVI calculation | **Installed** | BSD-3-Clause |
| `shapely` | Unpinned (`2.2.0` installed) | Geometry & WKT conversion | **Installed** | BSD-3-Clause; `detect.py` uses deprecated `shapely.ops.transform` |
| `pyproj` | Unpinned (`3.8.0` installed) | CRS transformations & WGS84 `Geod` | **Installed** | MIT |
| `certifi` | Unpinned (`2026.11.20` installed) | `CURL_CA_BUNDLE` SSL certs for `/vsicurl/` | **Installed** | MPL-2.0 |
| `torch` | Unpinned (`2.16.0` CPU wheel installed) | `max_pool2d` canopy peak detection (`canopy.py`) | **Installed (CPU)** | BSD-3-Clause; default PyPI installs CPU build—GPU requires `--index-url .../cu124` |
| `deepforest` | **MISSING** (`2.1.0` dry-run compatible) | `weecology/deepforest-tree` crown detection (`detect.py`) | **NOT IN `requirements.txt`** | MIT; pulls `torchvision`, `transformers`, `pytorch-lightning`, `geopandas`, `opencv-python-headless`, and downloads model weights from HuggingFace/PyTorch Hub on first run; causes `POST /api/trees` HTTP 500 when missing |
| `maplibre-gl` (Frontend CDN) | `4.7.1` (`cdnjs.cloudflare.com`) | Client-side 2D/3D WebGL map UI (`ritam/static/index.html`) | **CDN Loaded** | BSD-3-Clause; requires internet access |

---

## 2. Python Compatibility & Lock Snapshot

- `ritam/README.md` recommends Python `3.11`, and all declared packages in `ritam/requirements.txt` also install and pass `pip check` on Python `3.12.10`.
- `pip install --dry-run deepforest` resolved `deepforest-2.1.0` cleanly on Python `3.12.10`, though it adds ~50+ transitive ML/geospatial dependencies.
- `pip-audit` was not installed in the isolated venv; all packages in `requirements.txt` are unpinned, creating reproducibility risk across environments.
