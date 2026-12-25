# RITAM Integration Changelog

## Integrated from `origin/Ritam-MapRender` (`3c96dff` / `b4ec270`) & `origin/Ritam-3d-Rendering` (`d6dcc35`)

- **Added** `ai/ritam-raster-service/app/stac_and_canopy.py`: Element84 STAC Sentinel-2 L2A NDVI with Baseline `>= 04.00` negative-reflectance clamp fix + pure-NumPy Meta/WRI 1 m Canopy Height peak estimator.
- **Updated** `ai/ritam-raster-service/app/main.py`, `requirements.txt`, and `tests/test_processor.py`: Added `/stac/ndvi`, `/canopy/scan`, `certifi`, and unit tests.
- **Added** `backend-java/src/main/java/com/ritam/geospatial/controller/ProjectMapContextController.java` & `service/ProjectMapContextService.java` + `ProjectMapContextIntegrationTest.java`.
- **Updated** `backend-java/src/main/java/com/ritam/integration/ai/RasterServiceClient.java` & `Detectree2VerificationService.java` (IDOR fix on `listAnomalyReviews`).
- **Updated** `frontend/package.json`, `frontend/src/api/client.js`, `frontend/src/services/map/MapLayerConfig.js`, `frontend/src/services/map/MapTilerProvider.js` (UTF-8 fix), `frontend/src/components/UnifiedMapLibreMap.jsx`, `SpatialMap.jsx`, and `DigitalTwinView.jsx`.
