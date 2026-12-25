# RITAM End-to-End Test & Verification Report

**Execution Date:** 2026-12-25

| Test Suite | Command | Result | Details |
| :--- | :--- | :--- | :--- |
| **Python Raster Service** | `ai\ritam-raster-service\.venv\Scripts\python.exe -m pytest -v` | **5 passed, 0 failed** (`1.12 s`) | Includes `test_sentinel2_baseline_04_offset_clamping_and_chm_peaks` verifying NDVI `[-1, 1]` bounds |
| **Python Vision & Tree Intelligence** | `ai\ritam-vision-service\.venv\Scripts\python.exe -m pytest tests/ -v` | **11 passed, 0 failed** (`51.68 s`, 6 warnings) | Includes NoData, cloud mask, 1 m / 5 m co-registration, and Detectree2 adapter tests |
| **PostgreSQL 18.6 + PostGIS 3.7.0** | `mvn -B test -Dgroups=postgres` (with `backend-java/.env` loaded) | **1 passed, 0 failed** | Flyway `V1`–`V15` validated against live `ritam_db` |
| **Spring Boot H2GIS Suite** | `mvn -B test -DexcludedGroups=postgres` | **29 passed, 0 failed** (`01:06 min`) | Includes `ProjectMapContextIntegrationTest` (auth, `/map-context`, `/stac-ndvi`, `/canopy-height`, tenant isolation) & `Detectree2ComplianceIntegrationTest` |
| **Frontend Lint** | `npm run lint` (`oxlint` in `frontend/`) | **0 errors, 46 warnings** (`71 ms`, 32 files) | Fixed `MapTilerProvider.js` UTF-16LE encoding error |
| **Frontend Production Build** | `npm run build` (`vite build` in `frontend/`) | **PASS** (`2,181` modules, `2.00 s`) | Bundles `UnifiedMapLibreMap.jsx`, `maplibre-gl@4.7.1`, `three@0.147.0` |
| **Browser Live E2E (Chrome DevTools)** | Chrome DevTools MCP | **BLOCKED** | `DevToolsActivePort` unavailable (`ENOENT`); verified via `vite build`, `oxlint`, and Spring Boot `MockMvc` integration tests instead |
