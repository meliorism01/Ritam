# RITAM Live Data Validation Report (STAC Sentinel-2 & Canopy Height)

**Date:** 2026-12-26  
**Services:** `backend-java` (`8000`) -> `ritam-raster-service` (`8094`)

---

## 1. Live Element84 STAC Sentinel-2 L2A Verification

| Test ID | Request | Observed Output | Validation | Status |
| :--- | :--- | :--- | :--- | :--- |
| **DATA-01** | `GET /api/v1/projects/{pid}/map-context/stac-ndvi?lat=32.726&lon=74.857&radius_m=2000` | `200` (`15,401.1 ms`)<br>• `scene_id`: `S2B_43SDS_20261217_0_L2A`<br>• `date`: `2026-12-17`<br>• `cloud_cover_pct`: `0.956412`<br>• `mean_ndvi`: `0.7994`<br>• `min_ndvi`: `-1.0`, `max_ndvi`: `1.0`<br>• `valid_pixel_pct`: `91.67%`<br>• `source`: `ELEMENT84_SENTINEL2_L2A`<br>• `provenance`: `SATELLITE_OBSERVATION_10M` | NDVI strictly bounded in `[-1.0, +1.0]`; `8.33%` invalid/NoData pixels excluded; `corners` returned in `EPSG:4326` | **PASS** |
| **DATA-02** | `pytest` Baseline `04.00` `-0.1` offset test (`test_sentinel2_baseline_04_offset_clamping_and_chm_peaks`) | Low-reflectance (`< 0.1`) pixels clamped to `>= 0.0` before `(nir - red)/(nir + red)` | Confirmed fix prevents `11210.47` blow-up | **PASS** |

---

## 2. Live Meta/WRI 1 m Canopy Height Map Verification

| Test ID | Request | Observed Output | Validation | Status |
| :--- | :--- | :--- | :--- | :--- |
| **DATA-03** | `GET /api/v1/projects/{pid}/map-context/canopy-height?lat=32.726&lon=74.857&radius_m=500` | `200` (`33,524.3 ms`)<br>• `total`: `1079` peaks<br>• `trees`: `1079` `[lon, lat, height_m]`<br>• `cells`: `85` density grid cells<br>• `hist`: `5` height bins<br>• `source`: `META_WRI_1M_CHM`<br>• `provenance`: `AI_CANOPY_HEIGHT_ESTIMATE_1M` | Real model-derived 1 m global CHM COG tiles streamed via `/vsicurl/`; **not** ground-verified tree crowns | **PASS** |

---

## 3. Live Tree Intelligence (`ritam-vision-service:8095`)

- `POST /api/v1/projects/{pid}/detectree2/datasets` (64x64 `EPSG:32643` `0.10 m/px` GeoTIFF): **`201`** (`289.5 ms`), `imageryQualityStatus: ELIGIBLE`, `validCoveragePct: 100.0`.
- `POST /api/v1/projects/{pid}/detectree2/datasets/{id}/detect`: **`201`** (`99.7 ms`), `runStatus: DETECTREE2_UNAVAILABLE`, `detectionCount: 0` (honest Windows `detectron2` blocker; zero mocked detections).
