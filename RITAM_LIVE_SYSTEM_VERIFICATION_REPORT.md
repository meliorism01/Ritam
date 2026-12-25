# RITAM Live System Verification Report

**Date:** 2026-12-26  
**Target Commit:** `c68379959669499c692728f142b862651e07cfa1` (`main`)  
**Final Verdict:** **FUNCTIONAL WITH DOCUMENTED LIMITATIONS**

---

## 1. Live Service Startup & Health Matrix

| Test ID | Service / Port | Command / Request | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **SYS-01** | PostgreSQL 18.6 + PostGIS 3.7.0 (`5432`) | `Get-Service *postgres*` + `mvn -B test -Dgroups=postgres` | Running; Flyway `V1`–`V15` validated | **PASS** |
| **SYS-02** | `ritam-raster-service` (`8094`) | `GET http://127.0.0.1:8094/health` | `200` (`112.1 ms`): `{"status":"UP","service":"ritam-raster-service"}` | **PASS** |
| **SYS-03** | `ritam-vision-service` (`8095`) | `GET http://127.0.0.1:8095/health` | `200` (`76.0 ms`): `{"status":"UP","service":"ritam-vision-service","version":"1.1.0"}` | **PASS** |
| **SYS-04** | `backend-java` (`8000`) | `GET http://127.0.0.1:8000/actuator/health` | `200` (`327.8 ms`): `{"status":"UP"}` | **PASS** |
| **SYS-05** | `frontend` Vite (`5173`) | `GET http://localhost:5173/` | `200` (`1823` bytes); note `127.0.0.1:5173` refused because Vite binds IPv6 `localhost` by default without `--host` | **PASS** (`localhost`) |
| **SYS-06** | `ai/ritam-doc-ai` (`8091`/`8093`) | Directory check | No `.venv` provisioned; not started | **BLOCKED (Env)** |

---

## 2. Performance & Bundle Measurements

- **Backend Auth Register:** `195.1–816.2 ms`
- **PostGIS Project Creation:** `49.9–833.7 ms`
- **Unified `/map-context`:** `68.0–151.6 ms`
- **Live Element84 STAC Sentinel-2 NDVI:** `15,401.1 ms` (`15.4 s` end-to-end COG read + PNG encode)
- **Live Meta/WRI 1 m CHM Canopy Scan (`500 m`):** `33,524.3 ms` (`33.5 s` via `/vsicurl/`)
- **Frontend Production Bundle (`vite build`):** `3,176.72 kB` JS (`833.24 kB` gzip), `145.94 kB` CSS (`23.64 kB` gzip), `2,181` modules (`2.00 s`). Code-splitting (`manualChunks`) recommended for `maplibre-gl` and `three`.

---

## 3. Automated Suite Baseline

- `ai/ritam-raster-service` (`pytest -v`): **5 passed, 0 failed** (`1.12 s`).
- `ai/ritam-vision-service` (`pytest tests/ -v`): **11 passed, 0 failed** (`51.68 s`).
- `backend-java` PostgreSQL (`mvn -B test -Dgroups=postgres`): **1 passed, 0 failed**.
- `backend-java` H2GIS (`mvn -B test -DexcludedGroups=postgres`): **29 passed, 0 failed**.
- `frontend` (`oxlint` + `vite build`): **0 lint errors**, build **PASS**.
