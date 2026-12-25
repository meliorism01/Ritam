# RITAM System Architecture

RITAM uses a unified **React 19 + Java 21 Spring Boot + PostgreSQL 18 / PostGIS 3.7 + Python FastAPI** architecture. Spring Boot (`backend-java/`, port `8000`) is the sole authenticated gateway for persistence, multi-tenancy, and AI orchestration.

```mermaid
flowchart TB
    UI["React 19 + Vite Frontend (5173)<br/>UnifiedMapLibreMap (2D/3D) + Three.js + Phase 1–10 Views"]
    API["Java 21 Spring Boot Backend (8000)<br/>JWT Auth · Org Tenant Isolation · Flyway V1–V15"]
    DB[("PostgreSQL 18.6 + PostGIS 3.7.0 (5432)<br/>EPSG:4326 · GiST Indexes")]
    FS["LocalFileStorageService / MinIO<br/>SHA-256 Deduplicated Vault"]
    DOC["ai/ritam-doc-ai (8091/8093)<br/>PaddleOCR + Qwen3-VL-2B"]
    RASTER["ai/ritam-raster-service (8094)<br/>Rasterio · STAC NDVI · 1m CHM"]
    VISION["ai/ritam-vision-service (8095)<br/>RT-DETR · SAM 2.1 · Detectree2 · Co-Reg"]
    EXT["External Sources<br/>Element84 STAC · AWS Terrarium · Meta/WRI CHM · Esri/OSM · Copernicus CDSE"]

    UI -->|"REST + Bearer JWT"| API
    API -->|"JPA / Hibernate Spatial"| DB
    API -->|"ObjectStorageService"| FS
    API -->|"HTTP"| DOC
    API -->|"HTTP"| RASTER
    API -->|"HTTP"| VISION
    RASTER -->|"HTTPS / vsicurl"| EXT
    API -.->|"OAuth2 (creds required)"| EXT
```
