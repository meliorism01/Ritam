# RITAM Known Limitations

1. **Native Detectree2 `.pth` Inference (`BLOCKED` on Windows):** `detectron2` has no Windows Python 3.12 wheel; requires Linux/WSL2 Ubuntu + CUDA or Docker GPU container.
2. **Indian Aerial Tree Accuracy (`UNVERIFIED`):** No ground-truth-annotated Indian UAV/aerial dataset exists in the repository.
3. **Document AI Service (`BLOCKED` locally):** `ai/ritam-doc-ai` lacks a provisioned local `.venv` and requires PaddleOCR + Qwen3-VL-2B runtime setup.
4. **Copernicus CDSE (`BLOCKED` without creds):** Live CDSE OAuth2 returns `401 invalid_client` without valid external credentials (Element84 STAC NDVI works live without CDSE creds).
5. **Spring Boot `GlobalExceptionHandler` 404/405:** Unmapped routes/methods currently fall through to `Exception.class` (`500` instead of `404`/`405`).
6. **Frontend Bundle Size:** `vite build` JS chunk is `3,179.75 kB`; manual chunk splitting is recommended.
