# RITAM 10-Phase Pipeline Integration Matrix

| Phase | Module / Endpoint | Map Integration | Verification Status |
| :--- | :--- | :--- | :--- |
| **Phase 1: AI Document Intelligence** | `backend-java` `document/`, `ai/ritam-doc-ai` | Extracted coordinates feed Phase 2 | **Implemented** (Unit/Integration tested; live Qwen/OCR requires running Python service) |
| **Phase 2: Project Geospatial Intelligence** | `geospatial/`, `ProjectMapContextController` | `EPSG:4326` PostGIS `boundary_geojson` rendered on 2D/3D map | **Implemented & Tested** (`ProjectMapContextIntegrationTest`, `GeospatialWorkflowIntegrationTest`) |
| **Phase 3: Spatial Baseline Engine** | `baseline/`, `SpatialBaselineRepository` | Baseline metadata included in `/map-context` | **Implemented & Tested** |
| **Phase 4: Satellite Intelligence** | `satellite/`, `ai/ritam-raster-service` (`/stac/ndvi`) | Live Element84 STAC NDVI overlay (`RasterLayer`) with date cut-off | **Implemented & Tested** (NDVI `[-1, 1]` unit test; CDSE live OAuth2 **BLOCKED** without creds) |
| **Phase 5: Environmental Change Detection** | `change/`, `EnvironmentalChangeZone` | Change polygons rendered in 2D/3D with `AI_PREDICTION` provenance | **Implemented & Tested** |
| **Phase 6: AI Risk Intelligence** | `risk/`, `EnvironmentalRiskAssessment` | Risk scores & categories exposed in `/map-context` | **Implemented & Tested** |
| **Phase 7: Field Verification & Evidence Vault** | `field/`, `evidence/`, `ai/ritam-vision-service` | Field inspection pins rendered on map (`HUMAN_VERIFIED`) | **Implemented & Tested** |
| **Phase 8: Compliance Decision Engine** | `compliance/`, `ComplianceAssessment` | Compliance status exposed in `/map-context`; unverified AI findings separated | **Implemented & Tested** |
| **Phase 9: Reporting & Communication** | `reports/`, `communication/` | Consumes persisted project boundaries, changes, and decisions | **Implemented & Tested** |
| **Phase 10: Environmental Digital Twin** | `digitaltwin/`, `DigitalTwinView.jsx` | Embeds `<SpatialMap />` (Unified 2D/3D MapLibre) directly in Digital Twin UI | **Implemented & Tested** (`Phase9And10EndToEndIntegrationTest` + `vite build`) |
| **Tree Intelligence (`detectree2`)** | `treeverification/`, `tree_intelligence/` | Crowns, anomalies, and comparisons rendered on map; NoData & co-registration enforced | **Implemented (Synthetic Tested)**; native `.pth` inference **BLOCKED** on Windows Python 3.12 |
