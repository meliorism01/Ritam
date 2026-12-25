# `Ritam-MapRender` Teammate Requirements Checklist

Based on our isolated audit of `origin/Ritam-MapRender` (`b4ec27079985f99705b0c8b6dc42b63541e62085`):

## 1. Credentials & `.env` Files
- **Private `.env` from teammate:** **Not required** for any currently implemented endpoint (`/api/ndvi`, `/api/scan`, `/api/ortho`, `/api/change`, `/api/trees`, or `static/index.html`). All active map, terrain, STAC, and canopy sources are public endpoints.
- **Clarification needed on `ritam/.env.example`:** Confirm whether `BHUVAN_KEY` and `BHUVAN_TILE_URL` are obsolete placeholders to be removed, or whether an NRSC Bhuvan WMS layer is still planned (if planned, share only variable names/URL docs—never commit secrets to Git).

## 2. Missing Code / Dependency Fixes Needed from Teammate
- [ ] **Add `deepforest` (or remove unused `detect.detect_trees`) in `ritam/requirements.txt`** and pin exact package versions (`pip freeze` lockfile), as `/api/trees` currently fails with HTTP 500 (`ModuleNotFoundError`).
- [ ] **Restore root `README.md`** (commit `b4ec270` accidentally overwrote RITAM's root `README.md` instead of only updating `ritam/README.md`).
- [ ] **Fix `ritam/sentinel.py` Baseline `04.00` NDVI math bug** (clamp negative post-offset reflectance before division so `mean` NDVI stays within `[-1, 1]`).
- [ ] **Clarify integration target:** Confirm whether `ritam/static/index.html` is meant to be ported into `frontend/` (React 19 + Spring Boot PostGIS boundaries) and `ritam/sentinel.py` + `canopy.py` into `ai/ritam-raster-service` / `ai/ritam-vision-service`.
