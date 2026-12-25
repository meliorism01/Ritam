# RITAM Geospatial & 2D/3D Mapping Pipeline

1. **Unified Map Engine (`UnifiedMapLibreMap.jsx` + `MapLayerConfig.js`):** Single MapLibre GL JS `4.7.1` canvas supporting `2D MAP` (`pitch: 0`) and `3D TERRAIN` (`pitch: 55`, AWS Terrarium DEM `{z}/{x}/{y}.png` with `0.5x–3.0x` exaggeration, OpenFreeMap 3D buildings `>= z14`, and Three.js `0.147.0` `InstancedMesh` 3D trees).
2. **Satellite vs. Tree Distinction:**
   - **Sentinel-2 10 m NDVI** (`ai/ritam-raster-service/app/stac_and_canopy.py`) computes optical vegetation indices strictly clamped to `[-1.0, +1.0]` after Processing Baseline `>= 04.00` `-0.1` offset. Never used for individual tree counting.
   - **Detectree2 Pipeline** (`ai/ritam-vision-service/tree_intelligence/`) enforces `<= 0.25 m/px` GSD, extracts per-band NoData & cloud-excluded footprints (`INSUFFICIENT_EVIDENCE` if below `min_coverage_pct`), runs Harris+NCC+RANSAC co-registration (`REGISTRATION_FAILED` if RMSE > threshold), and matches crowns in auto-selected local UTM CRS.
   - **Three.js 3D Cones** visualize 1 m CHM height estimates (`AI_CANOPY_HEIGHT_ESTIMATE_1M`), distinct from Detectree2 crown polygons and human-verified field evidence.
