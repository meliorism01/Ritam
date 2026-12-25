# RITAM AI & Machine Learning Architecture

| Model / Service | Location | Input | Output | Status & Limitations |
| :--- | :--- | :--- | :--- | :--- |
| **PaddleOCR** | `ai/ritam-doc-ai` | Scanned clearance PDF pages | Page-attributed OCR text | **BLOCKED (Env)**: No `.venv` provisioned locally |
| **Qwen3-VL-2B-Instruct** | `ai/ritam-doc-ai` | Normalized document chunks | Structured project, geo, obligation JSON | **BLOCKED (Env)**: Requires dedicated `ritam-doc-ai` venv + weights |
| **RT-DETR (`PekingU/rtdetr_r50vd`)** | `ai/ritam-vision-service` | Field evidence photos | Bounding boxes & confidence | Apache-2.0; COCO pretrained (not tree-specialized) |
| **SAM 2.1 (`facebook/sam2.1-hiera-tiny`)** | `ai/ritam-vision-service` | Evidence photos + box prompts | Segmentation masks & GeoJSON | Apache-2.0 |
| **Detectree2 (`250312_flexi` / `230103_randresize_full`)** | `ai/ritam-vision-service/tree_intelligence` | High-res `<=0.25 m/px` RGB GeoTIFFs | `EPSG:4326` crown polygons | **BLOCKED** on Windows Python 3.12 (`detectron2` requires WSL2/Docker); Indian imagery **UNVERIFIED** |
| **Meta/WRI 1m CHM Peak Estimator** | `ai/ritam-raster-service` | `lat`, `lon`, `radius_m` | 1 m CHM local-maxima height points | Live via `/vsicurl/`; **exploratory AI height estimate only**, not ground-truth crowns |
