# RITAM Security & Performance Audit

## 1. Security Fixes & Hardening Applied
- **IDOR Fix (`Detectree2VerificationService.listAnomalyReviews`):** Verified `anomalyId` belongs to `projectId` (via `anomalyRepository.findById(anomalyId).filter(a -> a.getProjectId().equals(projectId))`) before returning review history.
- **Tenant-Isolated Map API (`ProjectMapContextController` / `ProjectMapContextService`):** All `/api/v1/projects/{projectId}/map-context*` endpoints enforce JWT authentication + `projectService.getProjectEntityAuthorized(projectId)` (`ProjectMapContextIntegrationTest` verified HTTP 403 `Forbidden` for rival organizations).
- **Eliminated Standalone Unauthenticated Port-8000 Server & Global Temp Race Condition:** Ported STAC NDVI and CHM logic into authenticated `ritam-raster-service` behind Spring Boot, removing `%TEMP%/ritam_trees.csv` shared file state and unbounded `/api/trees` DeepForest crash.
- **Parameterized Bounds:** Clamped `radius_m` (`<= 10000 m` for STAC NDVI, `<= 5000 m` for CHM) and `lat`/`lon` ranges to prevent resource exhaustion.

## 2. Performance & Remaining Concerns
- **3D Rendering:** `UnifiedMapLibreMap.jsx` uses Three.js `InstancedMesh` (capped at `MAX_TREES = 1500` in 1 draw call when `pitch >= 10`) and caps GeoJSON lists (`limit(50)` for change zones, anomalies, and inspections).
- **Bundle Size Warning:** `vite build` reports a `3,176.72 kB` JS bundle due to `maplibre-gl`, `three`, `@maptiler/sdk`, and `leaflet`; manual code-splitting is recommended for production optimization.
- **Residual Risks:** Legacy `SpatialMap2D.jsx` still contains unescaped tooltip HTML interpolation (superseded by `UnifiedMapLibreMap.jsx` via `SpatialMap.jsx`).
