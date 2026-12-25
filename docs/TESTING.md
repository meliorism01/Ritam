# RITAM Testing Guide

## Automated Test Commands & Latest Results (2026-12-26)

| Suite | Command | Latest Result |
| :--- | :--- | :--- |
| **Python Raster Service** | `cd ai\ritam-raster-service && .\.venv\Scripts\python.exe -m pytest -v` | **5 passed, 0 failed** (`1.12 s`) |
| **Python Vision & Tree** | `cd ai\ritam-vision-service && .\.venv\Scripts\python.exe -m pytest tests/ -v` | **11 passed, 0 failed** (`51.68 s`) |
| **Java PostgreSQL + PostGIS** | `cd backend-java && mvn -B test -Dgroups=postgres` (with `.env` loaded) | **1 passed, 0 failed** (`V1`–`V15` verified) |
| **Java H2GIS Suite** | `cd backend-java && mvn -B test -DexcludedGroups=postgres` | **29 passed, 0 failed** (`01:06 min`) |
| **Frontend Lint** | `cd frontend && npm run lint` (`oxlint`) | **0 errors** (`47 warnings`, `32` files) |
| **Frontend Build** | `cd frontend && npm run build` (`vite build`) | **PASS** (`2,181` modules, `2.02 s`) |
| **Live 2D/3D Chrome WebGL** | Puppeteer against `http://localhost:5173/` + `8000` | **PASS** (`pitch: 55°`, `12` Terrarium DEM tiles, `0` console errors) |
