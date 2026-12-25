# `Ritam-MapRender` Scientific & Geospatial Validation

**Audited Commit:** `b4ec27079985f99705b0c8b6dc42b63541e62085` (`origin/Ritam-MapRender`)

---

## 1. Critical Scientific Bug Found in `ritam/sentinel.py`

During live execution (`GET /api/ndvi?lat=32.726&lon=74.857&radius=2000`), `sentinel.py` returned **`mean: 11210.4697265625`**—an impossible NDVI value (valid NDVI must lie in `[-1.0, +1.0]`).

**Root Cause (`ritam/sentinel.py` lines 34–36):**
```python
off = -0.1 if str(props.get("s2:processing_baseline", "0")) >= "04.00" else 0
valid = (rd > 0) & (nr > 0)
rd, nr = rd * 1e-4 + off, nr * 1e-4 + off
v = np.where(valid, (nr - rd) / np.maximum(nr + rd, 1e-6), 0)
```
For Sentinel-2 Processing Baseline `>= 04.00`, `off = -0.1` shifts low-reflectance pixels (`rd * 1e-4 < 0.1`, e.g., water or shadow) negative. When `nr + rd < 0`, `np.maximum(nr + rd, 1e-6)` clamps the denominator to `1e-6`, causing `(nr - rd) / 1e-6` to blow up to thousands! Fix requires clamping `rd = np.maximum(rd, 0.0)` and `nr = np.maximum(nr, 0.0)` (or computing valid reflectance `(rd > 0) & (nr > 0)` after offset) and clipping NDVI to `[-1.0, 1.0]`.

---

## 2. Geospatial & Compliance Audit Findings

| Dimension | Observation in `ritam/` | Compliance / Scientific Assessment |
| :--- | :--- | :--- |
| **Cloud & Shadow Masking** | `sentinel.py` filters scene-level `eo:cloud_cover < 20%`, **no pixel-level SCL cloud/shadow masking** | **Partial** — clouds/shadows inside `<20%` scenes are not masked |
| **Canopy Height (`canopy.py`)** | Streams 1 m Meta/WRI global CHM (`alsgedi_global_v6_float/chm`) + `max_pool2d(5x5)` | **Estimate only** — 1 m CHM local maxima are global AI height estimates, NOT individual tree crown delineations or ground-verified tree counts |
| **Change Detection (`detect.py`)** | `vegetation_loss` diffs 2-band GeoTIFF NDVI (`drop > 0.2`, `min_ha >= 0.05`) using `WarpedVRT` | **No co-registration, no cloud mask, no NoData exclusion** beyond `nodata` value |
| **CRS & Area** | Uses `pyproj.Transformer` (`always_xy=True`) and `Geod(ellps="WGS84")` | Correct ellipsoidal area in `detect.py`; `sentinel.py` uses approximate meter-per-degree bbox formula |
| **Required Validation** | N/A | Requires ground-truth Indian UAV/field plots before any compliance decision use |
