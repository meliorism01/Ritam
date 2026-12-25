# RITAM Unresolved Issues Register

| Issue ID | Description | Affected Module | Severity | Root Cause | Required Action / Dependency |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **ISS-01** | Native Detectree2 / Detectron2 `.pth` inference cannot run on Windows Python 3.12 | `ai/ritam-vision-service/tree_intelligence/detectree2_adapter.py` | **HIGH (BLOCKED)** | No `detectron2` wheel for Windows Python 3.12; WSL2 and Docker not installed on host | Provision WSL2 Ubuntu 22.04 + CUDA or Docker NVIDIA Container Toolkit |
| **ISS-02** | Empirical Detectree2 accuracy on Indian aerial imagery unverified | `tree_intelligence/` | **HIGH (UNVERIFIED)** | Zero ground-truth-annotated Indian UAV/aerial datasets in repo | Acquire & annotate Indian UAV orthomosaics |
| **ISS-03** | Copernicus CDSE live OAuth2 fails (`401 invalid_client`) | `backend-java` `CopernicusClient` | **MEDIUM (BLOCKED)** | External CDSE client credentials required in `backend-java/.env` | Supply valid CDSE credentials (Element84 STAC NDVI works as fallback) |
| **ISS-04** | Automated Chrome DevTools browser E2E could not attach | Browser QA | **LOW (BLOCKED)** | `DevToolsActivePort` missing in Chrome user data dir | Launch Chrome with `--remote-debugging-port` for live WebGL visual QA |
| **ISS-05** | Vite production JS chunk (`3.18 MB`) exceeds 500 kB warning | `frontend/` | **LOW** | `maplibre-gl`, `three`, `@maptiler/sdk`, and `leaflet` bundled together | Add Rollup `manualChunks` and retire legacy `SpatialMap2D`/`3D` once approved |
