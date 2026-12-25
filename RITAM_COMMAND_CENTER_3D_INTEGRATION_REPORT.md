# RITAM Command Center 3D Integration Report

**Date:** 2026-12-26  
**Final Verdict:** **COMMAND CENTER 2D/3D FULLY FUNCTIONAL**

---

## 1. Exact Root Causes Discovered & Fixed

1. **`SpatialMap.jsx` Mode Override (Primary Bug):** `SpatialMap.jsx` declared `const [mode, setMode] = useState('2D');` and overwrote incoming `mode` / `setMode` props from `CommandCenter.jsx`, keeping `UnifiedMapLibreMap.jsx` permanently locked in `'2D'` even when the Command Center `[ 3D TERRAIN ]` button was clicked.
2. **AWS Terrarium DEM Tile URL Coordinate Order (`MapLayerConfig.js`):** `TERRAIN_DEM_SOURCE` used `{z}/{y}/{x}.png` instead of `{z}/{x}/{y}.png` (AWS Terrarium uses standard Slippy Map XYZ order, unlike Esri `{z}/{y}/{x}`).
3. **Toolbar Legibility & WebGL Cleanup (`UnifiedMapLibreMap.jsx`):**
   - Replaced transparent `btn-secondary` toolbar buttons with high-contrast dark-glass pills (`2D MAP` / `3D TERRAIN`, `Sentinel-2 NDVI`, `1m Canopy 3D`, `Layers`, zoom controls).
   - Added `maplibregl.NavigationControl({ visualizePitch: true })`, `ResizeObserver` (`map.resize()`), `map.on('error')` surfacing, `projectsRef`, Three.js `onRemove()` GPU resource disposal, and `Object3D` hoisting.

---

## 2. Mode-Flow & Live Browser WebGL Verification (Headless Chrome + SwiftShader WebGL)

Verified via Puppeteer against live `http://localhost:5173/` + `http://localhost:8000/` + PostgreSQL 18.6/PostGIS 3.7.0:

| Stage | Observed `window.__RITAM_MAPLIBRE__` State | Tile & Error Telemetry |
| :--- | :--- | :--- |
| **Default `2D MAP`** | `pitch: 0`, `terrain: null`, `zoom: 13.381`, `center: [77.52, 28.72]` | Canvas `1120x788`, `0` console errors |
| **Switched to `3D TERRAIN`** | `pitch: 55.0°`, `bearing: 35°`, `terrain: {"source":"dem","exaggeration":1.4}`, `elevationAtCenter: 304.13 m`, `buildingsVis: "visible"`, `zoom: 13.381` | `12` AWS Terrarium DEM tiles, `126` Esri Satellite tiles, `1` OpenFreeMap vector source; `0` HTTP `>= 400` errors; `0` console errors |
| **Switched back to `2D MAP`** | `pitch: 0`, `terrain: null`, `zoom: 13.381` | Project boundary, zoom, and overlays preserved |

### Captured Screenshots (Artifact Scratch Directory)
- `cc_2d_fixed.png`: Command Center in `2D MAP` mode with PostGIS boundary & right-side site drawer.
- `cc_3d_fixed.png`: Command Center in `3D TERRAIN` mode (`55°` pitch, AWS Terrarium DEM draped with Esri Satellite).
- `cc_3d_layers_fixed.png`: Layer Manager open in `3D TERRAIN` mode showing `Terrain Exaggeration 1.4x`, `3D Buildings (OpenFreeMap)`, and provenance-tagged environmental layers.

---

## 3. Build & Lint Results

- **Frontend Lint (`npm run lint` / `oxlint`):** **0 errors** (`47 warnings`, `32` files, `122 ms`).
- **Frontend Production Build (`npm run build` / `vite build`):** **PASS** (`2,181` modules, `2.02 s`).

---

## 4. Remaining Limitations

- Three.js `InstancedMesh` 3D trees render when **1m Canopy 3D** is loaded; native Detectree2 `.pth` crowns remain `BLOCKED` on Windows Python 3.12 (`detectron2` requires WSL2/Docker).
- Production Vite JS bundle is `3,179.75 kB` (code-splitting recommended).
