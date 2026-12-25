# RITAM Security Verification Report

**Date:** 2026-12-26  
**Target:** Live `backend-java` (`8000`) + PostgreSQL 18.6 + PostGIS 3.7.0

---

## 1. Live Security & Multi-Tenant Isolation Tests

| Test ID | Scenario | Expected | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **SEC-01** | Unauthenticated `GET /api/v1/projects/{pid}/map-context` | `401` / `403` | `403` | **PASS** |
| **SEC-02** | Forged/Invalid JWT `Bearer invalid.jwt.token` on `/map-context` | `401` / `403` | `403` | **PASS** |
| **SEC-03** | Cross-tenant `Org B` accessing `Org A` `/map-context` | `403` | `403` | **PASS** |
| **SEC-04** | Cross-tenant `Org B` accessing `Org A` `/map-context/stac-ndvi` | `403` | `403` | **PASS** |
| **SEC-05** | Cross-tenant `Org B` accessing `Org A` `/map-context/canopy-height` | `403` | `403` | **PASS** |
| **SEC-06** | Invalid GeoJSON polygon on `POST /api/v1/projects/` | `400` | `400` | **PASS** |
| **SEC-07** | Unreferenced GeoTIFF (`JAX_Tile_068_RGB_001.tif`) validation | Rejected | `INVALID_GEOREFERENCING` | **PASS** |

---

## 2. Defect Observed During Live Verification

- **`GlobalExceptionHandler` Fallback Mapping:** When hitting non-existent routes or wrong HTTP methods (`NoResourceFoundException`, `HttpRequestMethodNotSupportedException`), `GlobalExceptionHandler` currently falls through to `@ExceptionHandler(Exception.class)` and returns HTTP **`500`** instead of **`404`** / **`405`**. Recorded in `RITAM_FINAL_BLOCKERS_REGISTER.md` for cleanup in the next backend patch.
