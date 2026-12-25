# RITAM End-to-End Workflow Verification Report

**Date:** 2026-12-26  
**Environment:** Live PostgreSQL 18.6 + PostGIS 3.7.0 (`ritam_db`), Spring Boot (`8000`), `ritam-raster-service` (`8094`), `ritam-vision-service` (`8095`)

---

## 1. Live Workflow Execution (`Project ID: b3ee0b96-6146-4a57-b85c-b4d28162c8ef`)

| Step | Endpoint | HTTP Status | Latency | Verified Persisted / Returned Output | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Register Authority** | `POST /api/v1/auth/register` | `200` | `816.2 ms` (run 1) | JWT issued for `E2EOrg-*` | **PASS** |
| **2. Create PostGIS Project** | `POST /api/v1/projects/` | `201` | `49.9 ms` | `EPSG:4326` `MultiPolygon` persisted in PostGIS | **PASS** |
| **3. Unified Map Context (Initial)** | `GET /api/v1/projects/{pid}/map-context` | `200` | `151.6 ms` | Returns `project`, `baselines`, `satellite_observations`, `environmental_changes`, `risk_assessments`, `field_inspections`, `compliance_assessments`, `tree_crowns`, `tree_anomalies`, `tree_comparisons`, `digital_twin` | **PASS** |
| **4. Live STAC Sentinel-2 NDVI** | `GET /api/v1/projects/{pid}/map-context/stac-ndvi` | `200` | `15,401.1 ms` | `S2B_43SDS_20261217_0_L2A`, `mean_ndvi: 0.7994` (`[-1, 1]`), `91.67%` valid pixels | **PASS** |
| **5. Live Canopy Height Scan** | `GET /api/v1/projects/{pid}/map-context/canopy-height` | `200` | `33,524.3 ms` | `1,079` Meta/WRI 1 m CHM peaks (`AI_CANOPY_HEIGHT_ESTIMATE_1M`) | **PASS** |
| **6. Tree Dataset & Detect** | `POST .../detectree2/datasets` & `.../detect` | `201` / `201` | `289.5 ms` / `99.7 ms` | `ELIGIBLE` (`100%` valid); `runStatus: DETECTREE2_UNAVAILABLE` | **PASS (Honest Block)** |
| **7. Field Inspection** | `POST /api/v1/projects/{pid}/field-inspections` | `201` | `44.6 ms` | `aaae54eb-effc-4490-9a96-26fde029a87b` persisted | **PASS** |
| **8. Risk Assessment & Calc** | `POST .../risk-intelligence` & `.../calculate` | `201` / `200` | `162.5 ms` / `52.3 ms` | `9e429eef-a150-47dd-a980-3aa373992510` calculated | **PASS** |
| **9. Compliance Decision** | `POST /api/v1/projects/{pid}/compliance-decisions` | `201` | `82.0 ms` | `2a6fb0d8-...`, `overallStatus: NOT_ASSESSABLE` | **PASS** |
| **10. Environmental Report** | `GET /api/v1/reports/{pid}/summary` | `200` | `100.3 ms` | Aggregates project, compliance, counts, evidence, `generated_at` | **PASS** |
| **11. Digital Twin Snapshot** | `POST /api/v1/digital-twin/projects/{pid}/snapshots` | `201` | `110.8 ms` | Persisted snapshot | **PASS** |
| **12. Unified Map Context (Final)** | `GET /api/v1/projects/{pid}/map-context` | `200` | `68.0 ms` | Confirmed `inspections=1`, `risks=1`, `compliance=1`, `twins=1` | **PASS** |
