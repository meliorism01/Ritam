# RITAM API Reference

Interactive OpenAPI / Swagger UI is served by Spring Boot at `http://localhost:8000/swagger-ui.html` (`/v3/api-docs`).

| Domain | Base Route | Auth | Key Endpoints |
| :--- | :--- | :--- | :--- |
| **Auth** | `/api/v1/auth` | Public (`login`, `register`, `refresh`) | `POST /register`, `POST /login`, `POST /refresh` |
| **Projects** | `/api/v1/projects` | Bearer JWT | `POST /`, `GET /`, `GET /{projectId}` |
| **Unified 2D/3D Map** | `/api/v1/projects/{projectId}/map-context` | Bearer JWT | `GET /`, `GET /stac-ndvi`, `GET /canopy-height` |
| **Document AI** | `/api/v1/projects/{projectId}/documents` | Bearer JWT | Upload PDF, extract obligations/coords, approve/reject |
| **Geospatial** | `/api/v1/projects/{projectId}/geospatial` | Bearer JWT | Parse coords, import GeoJSON/KML/KMZ, validate |
| **Baselines & Satellite** | `/api/v1/projects/{projectId}/baselines`, `/satellite` | Bearer JWT | Baseline snapshots, CDSE scene search |
| **Change & Risk** | `/api/v1/projects/{projectId}/change-assessments`, `/risk-intelligence` | Bearer JWT | `POST /`, `POST /{id}/calculate`, `GET /alerts` |
| **Field & Evidence** | `/api/v1/projects/{projectId}/field-inspections`, `/evidence-vault` | Bearer JWT | `POST /field-inspections`, `POST /api/v1/evidence/{id}/vision-analyze` |
| **Detectree2 Trees** | `/api/v1/projects/{projectId}/detectree2` | Bearer JWT | `POST /datasets`, `POST /datasets/{id}/detect`, `POST /compare`, `GET /comparisons` |
| **Compliance & Reports** | `/api/v1/projects/{projectId}/compliance-decisions`, `/api/v1/reports` | Bearer JWT | `POST /compliance-decisions`, `GET /api/v1/reports/{projectId}/summary` |
| **Digital Twin** | `/api/v1/digital-twin/projects/{projectId}` | Bearer JWT | `GET /`, `GET /lifecycle`, `POST /snapshots` |
