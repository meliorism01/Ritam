# RITAM Dependency & Environment Report

## 1. Added / Verified Dependencies
- **Frontend (`frontend/package.json`):** Added pinned `maplibre-gl@4.7.1` (BSD-3-Clause) and `three@0.147.0` (MIT). Retained `@maptiler/sdk@^4.1.0`, `leaflet@^1.9.4`, `react@^19.2.8`.
- **Python Raster Service (`ai/ritam-raster-service/requirements.txt`):** Added `certifi` (already present in `.venv` as `2026.11.20`); implemented CHM peak detection in pure NumPy so `torch`/`scipy` are not required.
- **Java Backend (`backend-java/pom.xml`):** No new dependencies added; Java 21 / Spring Boot 3.3.5 / Hibernate Spatial / Flyway `V1`–`V15`.

## 2. Environment Variables Required

| Variable | Component | Mandatory? | Notes |
| :--- | :--- | :--- | :--- |
| `DATABASE_URL`, `DATABASE_USER`, `DATABASE_PASSWORD` | `backend-java` | **Yes** | Configured locally in gitignored `backend-java/.env` (`ritam_db`, `ritam_user`) |
| `SECRET_KEY` | `backend-java` | **Yes** | JWT signing secret in `backend-java/.env` |
| `VITE_MAPTILER_API_KEY` | `frontend` | **Optional** | Esri Satellite + OSM Streets + OpenFreeMap + AWS Terrarium work with **zero keys**; MapTiler Hybrid appears when key is set |
| `SENTINEL_CLIENT_ID`, `SENTINEL_CLIENT_SECRET` | `backend-java` | **Optional** | Required only for Copernicus CDSE; Element84 STAC NDVI (`/stac/ndvi`) works without CDSE keys |
