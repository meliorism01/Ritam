<div align="center">

# 🌍 RITAM — Environmental Intelligence & Compliance Platform

**Connecting environmental clearance obligations to spatial baselines, satellite monitoring, 2D/3D terrain intelligence, tree-crown verification, field evidence, and compliance decisions.**

![Java](https://img.shields.io/badge/Java-21-orange?style=for-the-badge&logo=openjdk)
![Spring Boot](https://img.shields.io/badge/Spring%20Boot-3.3.5-6DB33F?style=for-the-badge&logo=springboot)
![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL%2018-PostGIS%203.7-336791?style=for-the-badge&logo=postgresql)
![MapLibre](https://img.shields.io/badge/MapLibre%20GL-4.7.1-396CB2?style=for-the-badge)
![Three.js](https://img.shields.io/badge/Three.js-0.147.0-000000?style=for-the-badge&logo=threedotjs)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python)

[Architecture](docs/architecture.md) • [Start Guide](docs/START_GUIDE.md) • [API Reference](docs/API_REFERENCE.md) • [Database Schema](docs/DATABASE_SCHEMA.md) • [Testing](docs/TESTING.md) • [Known Limitations](docs/KNOWN_LIMITATIONS.md)

</div>

---

## 1. Project Identity

**RITAM** is an **Environmental Intelligence & Compliance Platform** built for **environmental authorities, infrastructure project proponents, field verification officers, and GIS/compliance auditors**.

- **Problem Solved:** Environmental clearance conditions (plantation targets, vegetation conservation, corridor boundaries) are typically locked inside multi-page PDFs and disconnected from satellite observations, ground photographs, and compliance audits.
- **Core Differentiator:** RITAM unifies **multi-tenant PostGIS persistence**, **10-phase compliance traceability**, **NoData- and co-registration-gated tree intelligence**, and a **single-canvas MapLibre 2D/3D + Three.js spatial console** backed by an authoritative Java 21 Spring Boot API.

---

## 2. Visual Introduction

All screenshots below are genuine captures from live Chrome WebGL verification of `http://localhost:5173/` connected to `backend-java` (`:8000`) and PostgreSQL 18.6 + PostGIS 3.7.0 (`2026-12-26`).

| Command Center — 2D Map (`pitch: 0°`) | Command Center — 3D Terrain (`pitch: 55°`, AWS Terrarium DEM) |
| :---: | :---: |
| ![Command Center 2D](docs/screenshots/command-center-2d.png) | ![Command Center 3D](docs/screenshots/command-center-3d.png) |

| Command Center — 3D Layer Manager & Provenance Controls |
| :---: |
| ![Command Center 3D Layers](docs/screenshots/command-center-3d-layers.png) |

> *Note: Additional views (Satellite Monitoring, Risk Intelligence, Digital Twin, Reports) can be captured locally after logging in via the [Start Guide](docs/START_GUIDE.md).*

---

## 3. What RITAM Does

RITAM transforms static environmental project records into a traceable, evidence-backed spatial lifecycle:

`Project Input` → `Document Intelligence` → `Geospatial Intelligence` → `Spatial Baseline` → `Satellite Intelligence` → `Change Detection` → `Risk Intelligence` → `Field Verification` → `Compliance Decision` → `Reporting` → `Environmental Digital Twin`

---

## 4. Complete Feature Matrix

| Phase | Module | Purpose | Implementation Status |
| :---: | :--- | :--- | :--- |
| **1** | **AI Document Intelligence** | PDF text extraction, PaddleOCR, Qwen3-VL obligation/coordinate extraction & human approval | **IMPLEMENTED BUT NOT FULLY VERIFIED** (`ai/ritam-doc-ai` needs local `.venv`) |
| **2** | **Project Geospatial Intelligence** | Decimal/DMS/UTM parsing, GeoJSON/KML/KMZ import, geometry validation, PostGIS `EPSG:4326` | **IMPLEMENTED AND VERIFIED** |
| **3** | **Spatial Baseline Engine** | Approved project baseline snapshots & quality flags | **IMPLEMENTED AND VERIFIED** |
| **4** | **Satellite Intelligence** | Element84 STAC Sentinel-2 L2A NDVI (`[-1, 1]` clamped) + Copernicus CDSE provider | **IMPLEMENTED AND VERIFIED** (STAC live; CDSE **BLOCKED** without creds) |
| **5** | **Environmental Change Detection** | Multi-temporal NDVI decline/gain zones & spatial anomalies | **IMPLEMENTED AND VERIFIED** |
| **6** | **AI Risk Intelligence** | Obligation risk scoring, categories, alerts & review workflow | **IMPLEMENTED AND VERIFIED** |
| **7** | **Field Verification & Evidence Vault** | Inspections, SHA-256 evidence vault, RT-DETR & SAM 2.1 analysis | **IMPLEMENTED AND VERIFIED** |
| **8** | **Compliance Decision Engine** | Authority-gated compliance assessments & corrective actions | **IMPLEMENTED AND VERIFIED** |
| **9** | **Reporting & Communication** | Centralized project summaries, PDF export & departmental notices | **IMPLEMENTED AND VERIFIED** |
| **10** | **Environmental Digital Twin** | Lifecycle graph, NDVI history & embedded 2D/3D geospatial twin | **IMPLEMENTED AND VERIFIED** |
| **—** | **Detectree2 Tree Intelligence** | NoData/cloud exclusion, Harris+NCC+RANSAC co-registration, UTM temporal matching | **BLOCKED BY EXTERNAL DEPENDENCIES** (`detectron2` needs Linux/WSL2; logic tested synthetically) |

---

## 5. Geospatial Intelligence (2D & 3D)

Detailed pipeline documentation: [docs/GEOSPATIAL_PIPELINE.md](docs/GEOSPATIAL_PIPELINE.md)

- **Unified Engine (`UnifiedMapLibreMap.jsx` + `MapLayerConfig.js`):** Single MapLibre GL JS `4.7.1` instance switching seamlessly between `2D MAP` (`pitch: 0°`) and `3D TERRAIN` (`pitch: 55°`) while preserving selected project, bounds, zoom, active layers, opacity, and date filters.
- **3D Terrain & Buildings:** AWS Terrarium DEM (`{z}/{x}/{y}.png`, `0.5x–3.0x` exaggeration) + OpenFreeMap vector 3D buildings (`z >= 14`) + zero-key Esri World Imagery / OSM Streets (plus optional MapTiler Hybrid).
- **Scientific Distinctions:**
  - **Detectree2 Crowns (`treeCrowns`):** High-res (`<= 0.25 m/px`) individual crown polygons (distinct from 10 m Sentinel-2 NDVI).
  - **Meta/WRI 1 m CHM (`canopyPeaks`):** Global AI canopy-height local-maxima estimates (`/canopy/scan`).
  - **Three.js `InstancedMesh` (`threejs-trees-3d`):** Procedural 3D cone visualizations draped on terrain at CHM peak coordinates—**not** ground-verified tree crowns.

---

## 6. AI and Machine Learning Architecture

Detailed AI documentation: [docs/AI_ML_ARCHITECTURE.md](docs/AI_ML_ARCHITECTURE.md)

| Model / Engine | Service | Input | Output | License & Status |
| :--- | :--- | :--- | :--- | :--- |
| **PaddleOCR** | `ai/ritam-doc-ai` | Scanned PDF pages | Page-level text | Apache-2.0 (`ritam-doc-ai` venv not provisioned) |
| **Qwen3-VL-2B-Instruct** | `ai/ritam-doc-ai` | Normalized document chunks | Structured JSON | Apache-2.0 (model weights required locally) |
| **RT-DETR (`PekingU/rtdetr_r50vd`)** | `ai/ritam-vision-service` | Field photos | Bounding boxes | Apache-2.0 (COCO pretrained) |
| **SAM 2.1 (`facebook/sam2.1-hiera-tiny`)** | `ai/ritam-vision-service` | Evidence photos + boxes | Masks & GeoJSON | Apache-2.0 |
| **Detectree2 (`250312_flexi`)** | `ai/ritam-vision-service` | `<=0.25 m/px` RGB GeoTIFF | Crown polygons | MIT / Apache-2.0 (`detectron2` **BLOCKED** on Windows Python 3.12) |
| **Harris+NCC+RANSAC & Rasterio NDVI** | `ritam-vision` / `ritam-raster` | GeoTIFF pairs / STAC COGs | Shift matrix / `[-1, 1]` NDVI | **IMPLEMENTED AND VERIFIED** |

---

## 7. System Architecture

Detailed architecture: [docs/architecture.md](docs/architecture.md)

```mermaid
flowchart LR
    UI["React 19 + Vite (5173)<br/>UnifiedMapLibreMap + Three.js"] -->|"REST + JWT"| API["Spring Boot 3.3.5 / Java 21 (8000)<br/>Phases 1–10 + ProjectMapContext"]
    API -->|"JPA / Hibernate Spatial / Flyway V1–V15"| DB[("PostgreSQL 18.6 + PostGIS 3.7 (5432)")]
    API -->|"ObjectStorageService"| FS["Local Storage / MinIO (SHA-256)"]
    API -->|"HTTP"| DOC["ai/ritam-doc-ai (8091/8093)"]
    API -->|"HTTP"| RASTER["ai/ritam-raster-service (8094)"]
    API -->|"HTTP"| VISION["ai/ritam-vision-service (8095)"]
    RASTER -->|"HTTPS / vsicurl"| EXT["Element84 STAC · Meta/WRI CHM"]
    UI -->|"XYZ / Vector / DEM"| TILES["Esri · OSM · OpenFreeMap · AWS Terrarium"]
    API -.->|"OAuth2 (creds required)"| CDSE["Copernicus CDSE"]
```

---

## 8. Technology Stack

| Layer | Technologies & Verified Versions |
| :--- | :--- |
| **Frontend** | React `19.2.8`, Vite `8.2.2`, `maplibre-gl` `4.7.1`, `three` `0.147.0`, `leaflet` `1.9.4`, `@turf/turf` `7.4.0`, `lucide-react` `1.37.0` |
| **Backend** | Java `21`, Spring Boot `3.3.5`, Maven, Spring Security (JWT + BCrypt), Spring Data JPA, Hibernate Spatial `6.5.3`, Flyway |
| **Database** | PostgreSQL `18.6`, PostGIS `3.7.0`, `uuid-ossp`, H2GIS (`test` profile) |
| **AI & Geospatial (Python)** | Python `3.12.10`, FastAPI, Uvicorn, Rasterio `1.5.2`, NumPy `2.5.5`, Shapely `2.2.0`, PyProj `3.8.0`, PyTorch `2.7.1+cu118`, SciPy `1.18.1` |
| **Testing & Lint** | JUnit 5, MockMvc, `pytest` `9.2.0`, `oxlint` `1.79.0`, Puppeteer (Chrome WebGL) |

---

## 9. Database Architecture

Detailed schema: [docs/DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md) · Flyway migrations: `backend-java/src/main/resources/db/migration/V1`–`V15`

```mermaid
erDiagram
    organizations ||--o{ users : contains
    organizations ||--o{ projects : owns
    projects ||--o{ environmental_obligations : defines
    projects ||--o{ spatial_baselines : snapshots
    projects ||--o{ satellite_observations : tracks
    projects ||--o{ environmental_change_assessments : evaluates
    projects ||--o{ field_inspections : assigns
    projects ||--o{ compliance_assessments : decides
    projects ||--o{ tree_verification_datasets : stores
    tree_verification_datasets ||--o{ tree_detection_runs : executes
    tree_detection_runs ||--o{ tree_crown_detections : produces
    tree_detection_runs ||--o{ tree_comparison_assessments : compares
```

All spatial columns use `EPSG:4326` with PostGIS `GiST` indexes (`V1`–`V15` verified on PostgreSQL 18.6 + PostGIS 3.7.0).

---

## 10. Security Architecture

Detailed security guide: [docs/SECURITY.md](docs/SECURITY.md)

- **JWT & BCrypt:** Stateless `Bearer` JWT authentication (`JwtAuthenticationFilter`), BCrypt password hashing, and `@PreAuthorize` role checks (`AUTHORITY`, `DEVELOPER`, `FIELD_OFFICER`, `ADMIN`).
- **Tenant & Project Isolation:** Every project endpoint calls `projectService.getProjectEntityAuthorized(projectId)` (`403 Forbidden` verified for unauthenticated, forged JWT, and cross-organization requests).
- **IDOR & Storage Protection:** Child endpoints verify parent `projectId` ownership; `LocalFileStorageService` enforces SHA-256 integrity and path-traversal guards.

---

## 11. API Documentation

Full endpoint reference: [docs/API_REFERENCE.md](docs/API_REFERENCE.md) · Live Swagger UI: `http://localhost:8000/swagger-ui.html`

| Method | Route | Purpose | Auth |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/auth/register` / `/login` | Register or obtain JWT access token | Public |
| `POST` / `GET` | `/api/v1/projects/` | Create/list PostGIS `EPSG:4326` projects | JWT |
| `GET` | `/api/v1/projects/{projectId}/map-context` | Unified Phases 1–10 + Detectree2 map payload | JWT |
| `GET` | `/api/v1/projects/{projectId}/map-context/stac-ndvi` | Live Element84 Sentinel-2 L2A NDVI overlay | JWT |
| `GET` | `/api/v1/projects/{projectId}/map-context/canopy-height` | Live Meta/WRI 1 m CHM canopy scan | JWT |
| `POST` | `/api/v1/projects/{projectId}/detectree2/datasets` | Upload & validate UAV GeoTIFF (`<=0.25 m/px`) | JWT |
| `POST` | `/api/v1/projects/{projectId}/detectree2/compare` | NoData + co-registered temporal crown compare | JWT |
| `POST` | `/api/v1/projects/{projectId}/field-inspections` | Create geotagged field verification task | JWT |
| `POST` | `/api/v1/projects/{projectId}/risk-intelligence` | Create & calculate risk assessment | JWT |
| `POST` | `/api/v1/projects/{projectId}/compliance-decisions` | Generate compliance assessment | JWT |
| `GET` | `/api/v1/reports/{projectId}/summary` | Aggregated environmental compliance summary | JWT |
| `POST` | `/api/v1/digital-twin/projects/{projectId}/snapshots` | Capture Digital Twin state snapshot | JWT |

---

## 12. Repository Structure

```text
RITAM/
├── backend-java/               # Primary Java 21 Spring Boot backend (Phases 1–10, Flyway V1–V15)
├── frontend/                   # React 19 + Vite UI + UnifiedMapLibreMap (2D/3D + Three.js)
├── ai/
│   ├── ritam-raster-service/   # FastAPI Rasterio NDVI, change detection, Element84 STAC, 1m CHM
│   ├── ritam-vision-service/   # FastAPI RT-DETR, SAM 2.1, Detectree2, NoData & co-registration
│   ├── ritam-doc-ai/           # PaddleOCR + Qwen3-VL-2B document extraction service
│   ├── datasets/               # Tree detection/segmentation dataset schema templates
│   └── skysplat-service/       # Experimental 3D Gaussian Splatting tools
├── docs/                       # Architecture, setup, API, DB schema, testing & screenshots
├── backend/                    # Legacy FastAPI prototype (superseded by backend-java/)
└── docker-compose.yml          # Local PostgreSQL + MinIO container definitions
```

---

## 13. Installation and Local Setup

Full step-by-step instructions: [docs/START_GUIDE.md](docs/START_GUIDE.md)

### Prerequisites
- **Git**, **Java 21**, **Maven 3.9+**, **Node.js 20+ & npm**, **Python 3.12**, **PostgreSQL 18 + PostGIS 3.7** (optional NVIDIA GPU for Vision/Doc AI).

### Step 1: Clone repository
```bash
git clone https://github.com/meliorism01/Ritam.git
cd Ritam
```

### Step 2: Configure PostgreSQL & PostGIS
Create `ritam_user` and `ritam_db`, then enable `CREATE EXTENSION IF NOT EXISTS postgis;` and `CREATE EXTENSION IF NOT EXISTS "uuid-ossp";`.

### Step 3: Configure environment variables
Copy `backend-java/.env.example` → `backend-java/.env` (gitignored):
```env
DATABASE_URL=jdbc:postgresql://localhost:5432/ritam_db
DATABASE_USER=ritam_user
DATABASE_PASSWORD=<your-local-password>
SECRET_KEY=<your-256-bit-jwt-secret>
STORAGE_PROVIDER=local
LOCAL_STORAGE_PATH=./storage/ritam
```
Optional: `VITE_MAPTILER_API_KEY` (in `frontend/.env`), `SENTINEL_CLIENT_ID` / `SENTINEL_CLIENT_SECRET` (for Copernicus CDSE).

### Step 4–6: Start services
1. **Raster Service (`:8094`):** `cd ai\ritam-raster-service && .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8094`
2. **Vision Service (`:8095`):** `cd ai\ritam-vision-service && .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8095`
3. **Spring Boot (`:8000`):** Load `backend-java/.env` and run `mvn spring-boot:run`
4. **Frontend (`:5173`):** `cd frontend && npm install && npm run dev -- --host --port 5173`

### Step 7–8: Verify & First-Time Usage
- Open `http://localhost:5173/`, `http://localhost:8000/actuator/health`, `http://localhost:8094/health`, `http://localhost:8095/health`.
- Register/Login → Create a Project with a GeoJSON boundary → Open **Command Center** → Toggle **`2D MAP` / `3D TERRAIN`** → Click **Sentinel-2 NDVI** or **1m Canopy 3D** → Explore **Risk**, **Field Vault**, **Reports**, and **Digital Twin** *(Document AI requires provisioning `ai/ritam-doc-ai` venv)*.

---

## 14. Testing Guide

Full testing report: [docs/TESTING.md](docs/TESTING.md) (verified **2026-12-26**):

- **Python Raster (`pytest -v`):** `5 passed, 0 failed` (`1.12 s`)
- **Python Vision & Tree (`pytest tests/ -v`):** `11 passed, 0 failed` (`51.68 s`)
- **Java PostgreSQL + PostGIS (`mvn -B test -Dgroups=postgres`):** `1 passed, 0 failed` (`V1`–`V15` verified)
- **Java H2GIS Suite (`mvn -B test -DexcludedGroups=postgres`):** `29 passed, 0 failed` (`01:06 min`)
- **Frontend Lint (`npm run lint`) & Build (`npm run build`):** `0 errors` (`47` warnings), `vite build` `PASS` (`2,181` modules, `2.02 s`)
- **Live Chrome WebGL 2D/3D Verification:** `PASS` (`pitch: 55°`, `12` AWS Terrarium DEM tiles, `0` console errors)

---

## 15. Configuration and External Services

| Service | Mandatory? | Notes |
| :--- | :--- | :--- |
| **PostgreSQL 18 + PostGIS 3.7** | **Mandatory** | Core spatial persistence & Flyway `V1`–`V15` |
| **Element84 STAC / Esri / OSM / OpenFreeMap / AWS Terrarium / Meta CHM** | **Runtime (No Keys)** | Public endpoints used for 2D/3D basemaps, DEM, STAC NDVI & CHM |
| **MapTiler (`VITE_MAPTILER_API_KEY`)** | **Optional** | Adds MapTiler Hybrid basemap when configured |
| **Copernicus CDSE (`SENTINEL_CLIENT_ID/SECRET`)** | **Optional** | Required only for CDSE APIs (Element84 STAC works without it) |

---

## 16. Known Limitations

See [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md) for details:
- **Detectree2 `.pth` inference** is **BLOCKED** on Windows Python 3.12 (`detectron2` requires Linux/WSL2/Docker).
- **Empirical Indian UAV crown accuracy** is **UNVERIFIED** (no labelled Indian dataset in repository).
- **`ai/ritam-doc-ai`** lacks a local `.venv`; **Copernicus CDSE** requires valid external credentials.
- **`GlobalExceptionHandler`** returns `500` on unmapped 404/405 Spring MVC exceptions.

---

## 17. Roadmap

- **Completed:** Phases 1–10 Spring Boot APIs & Flyway `V1`–`V15`, NoData/cloud exclusion, Harris+NCC+RANSAC co-registration, unified MapLibre 2D/3D + Three.js Command Center.
- **In Progress:** Production Vite bundle code-splitting, Spring Boot 404/405 exception handler refinement.
- **Planned:** WSL2/Docker CUDA container for live Detectree2 inference, annotated Indian UAV crown validation dataset, automated CI pipeline.

---

## 18. Contribution Guide

1. Fork the repository and create a feature branch from `main` (`git checkout -b feat/your-change`).
2. Follow existing Java/Python/React conventions and never commit `.env` files, credentials, or build artifacts.
3. Run the relevant `pytest`, `mvn test`, `npm run lint`, and `npm run build` checks before opening a Pull Request.

---

## 19. License and Acknowledgements

- **Repository License:** No root `LICENSE` file is currently present in this repository.
- **Third-Party Acknowledgements:** Built with MapLibre GL JS (BSD-3-Clause), Three.js (MIT), Leaflet (BSD-2-Clause), Spring Boot (Apache-2.0), PostgreSQL/PostGIS (PostgreSQL/GPL-2.0), Rasterio/Shapely (BSD-3-Clause), RT-DETR & SAM 2.1 (Apache-2.0), Detectree2 (MIT), Element84 Earth Search STAC, OpenFreeMap/OpenStreetMap, Esri World Imagery, AWS Terrain Tiles, and Meta/WRI Global Canopy Height Map. Full attribution: [docs/MODEL_LICENSES_AND_ATTRIBUTION.md](docs/MODEL_LICENSES_AND_ATTRIBUTION.md).
