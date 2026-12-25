# RITAM Deployment Guide

1. **Database:** Provision PostgreSQL 18 + PostGIS 3.7 (`uuid-ossp` + `postgis` extensions). Flyway automatically applies `V1`–`V15` on Spring Boot startup.
2. **Backend (`backend-java/`):** Build with `mvn clean package -DskipTests` or `backend-java/Dockerfile`, supplying `DATABASE_URL`, `DATABASE_USER`, `DATABASE_PASSWORD`, `SECRET_KEY`, `STORAGE_PROVIDER` (`local` or `minio`), and Python service URLs (`RASTER_SERVICE_URL`, `VISION_SERVICE_URL`, `PADDLE_OCR_URL`, `QWEN_DOC_AI_URL`).
3. **Python Services:** Deploy `ai/ritam-raster-service` (`8094`) and `ai/ritam-vision-service` (`8095`) with Uvicorn/Gunicorn. For native Detectree2 `.pth` inference, deploy `ritam-vision-service` in Linux/Docker with CUDA + `detectron2` + `detectree2`.
4. **Frontend (`frontend/`):** Build static bundle via `npm run build` (`frontend/dist/`) and serve behind Nginx/CDN with API proxy to `:8000`.
