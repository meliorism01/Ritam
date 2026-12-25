# RITAM 3D — Global Satellite Tree Scanner

Interactive 3D satellite tree scanner and single-tree inspector built with **MapLibre GL JS**, **Three.js**, **Esri World Imagery**, and **AWS Terrarium DEM** elevation tiles (no API keys required).

## Features
- **Real-time Satellite Canopy Scanner (`0–20 km`):** Animated grid & radar sweep inside the scan circle that samples live satellite imagery pixels to detect vegetated canopy patches and estimate tree counts.
- **Global Location & GPS:** Search any city or `lat, lng` coordinates, click **Place Scanner** to drop the circle anywhere on Earth, or click **My Location** for GPS centering.
- **Sculpted 3D Trees on Live Terrain:** Tapered bark-textured trunks, 4 branches, and 3 North-Indian species silhouettes placed directly on live 3D DEM terrain elevation.
- **Single Tree Inspector:** Click any tree or use **Prev / Next** + **Zoom to Tree** to inspect `tree_id`, `type_of_tree`, `height`, and `(x, y, z)` coordinates.
- **Clean CSV Export & Import:** Downloads `tree_id,type_of_tree,height_m,x,y,z` CSV files and supports re-uploading your own RITAM CSV exports.

## Run Locally

```bash
npm start
# or: node server.js
```

Open **http://127.0.0.1:8080** in your browser.

## Push to Your Git Repository

```bash
git remote add origin <YOUR_REPO_URL>
git branch -M main
git push -u origin main
```
