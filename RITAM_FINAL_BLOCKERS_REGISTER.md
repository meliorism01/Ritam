# RITAM Final Blockers & Issues Register

**Date:** 2026-12-26

| ID | Component | Status | Exact Observed Error / Evidence | Root Cause | Impact |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **BLK-01** | Browser 2D/3D Live Visual Verification | **BLOCKED** | `ENOENT: no such file or directory, open 'C:\Users\MANIK MEHRA\AppData\Local\Google\Chrome\User Data\DevToolsActivePort'` | Chrome remote debugging not enabled on host | Interactive WebGL 2D/3D map, layer toggles, and 3D terrain could not be driven in a live browser |
| **BLK-02** | Native Detectree2 `.pth` Inference (`ritam-vision-service:8095`) | **BLOCKED** | Live `POST .../detectree2/datasets/{id}/detect` returned `runStatus: DETECTREE2_UNAVAILABLE`, `count: 0` | `detectron2` has no Windows Python 3.12 wheel; WSL2/Docker not installed | Real `.pth` tree crown inference cannot run natively on Windows |
| **BLK-03** | `ai/ritam-doc-ai` (PaddleOCR + Qwen3-VL) | **BLOCKED (Env)** | No `.venv` in `ai/ritam-doc-ai` | Dedicated OCR/Qwen Python environment not provisioned | Phase 1 live PDF OCR/extraction service not started |
| **BLK-04** | Copernicus CDSE Live OAuth2 | **BLOCKED (Creds)** | `401 invalid_client` without valid external credentials | External CDSE credentials required | Live CDSE Sentinel-1/2 downloads blocked (Element84 STAC NDVI works live as fallback) |
| **BLK-05** | Indian Aerial Tree Accuracy | **UNVERIFIED** | 0 ground-truth-annotated Indian UAV/aerial datasets in repo | No labelled Indian imagery | Model Precision/Recall/F1/IoU unmeasured on Indian sites |
| **ISS-06** | `GlobalExceptionHandler` 404/405 handling | **PARTIAL / DEFECT** | `NoResourceFoundException` & `HttpRequestMethodNotSupportedException` returned HTTP `500` in `task-2364.log` | Missing explicit `@ExceptionHandler` for Spring MVC 404/405 exceptions | Wrong route/method returns `500` instead of `404`/`405` |
| **ISS-07** | Vite Dev Server IPv4 Binding | **MINOR** | `http://localhost:5173/` returned `200`, while `http://127.0.0.1:5173/` refused (`WinError 10061`) | Vite binds IPv6 `localhost` without `--host` on Windows | Local scripts targeting `127.0.0.1` instead of `localhost` fail unless `--host` is passed |
