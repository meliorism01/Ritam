# RITAM Unified 2D & 3D Map Architecture

```text
React 19 Frontend (UnifiedMapLibreMap.jsx + SpatialMap.jsx + DigitalTwinView.jsx)
  ├── MapLibre GL JS 4.7.1 (Single Canvas for 2D & 3D)
  │     ├── Basemaps: Esri World Imagery | OSM Streets | Optional MapTiler Hybrid
  │     ├── 3D Terrain: AWS Terrarium DEM (exaggeration 0.5x–3.0x)
  │     ├── 3D Buildings: OpenFreeMap Vector (fill-extrusion >= z14)
  │     └── 3D Trees: Three.js 0.147.0 InstancedMesh Custom Layer
  │
  ├── Authenticated Spring Boot APIs (/api/v1/projects/{projectId}/map-context)
  │     ├── PostGIS EPSG:4326 Project Boundaries & Spatial Baselines
  │     ├── Phase 5 Change Zones & Phase 6 Risk Assessments
  │     ├── Phase 7 Field Inspections & Verified Evidence
  │     └── Detectree2 Tree Crowns, Temporal Anomalies & Comparisons
  │
  └── Raster Proxy (/map-context/stac-ndvi & /map-context/canopy-height)
        └── ai/ritam-raster-service (/stac/ndvi & /canopy/scan)
```

- **2D ↔ 3D Continuity:** `UnifiedMapLibreMap.jsx` mutates pitch, terrain, and `buildings-3d` visibility on a single `maplibregl.Map` instance, preserving `selectedProject`, geographic bounds, active overlays, opacity sliders, and `targetDate`.
- **Provenance Separation:** Every overlay carries a badge (`Raw Satellite`, `AI Estimate`, `Verified Field`, `Approved Record`, `Baseline`).
