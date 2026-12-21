import json
from pathlib import Path
from typing import Any, Dict, List, Set

from app.models.tree_taxonomy import TREE_CLASS_ID_TO_NAME


def validate_coco_dataset(coco_json_path: Path) -> Dict[str, Any]:
    if not coco_json_path.exists():
        return {"valid": False, "status": "BLOCKED_BY_DATASET", "error": f"Missing {coco_json_path}"}
    data = json.loads(coco_json_path.read_text(encoding="utf-8"))
    images = data.get("images", [])
    annotations = data.get("annotations", [])
    categories = {c["id"]: c["name"] for c in data.get("categories", [])}
    if not images or not annotations:
        return {"valid": False, "status": "BLOCKED_BY_DATASET", "error": "Dataset contains 0 images or 0 annotations."}
    sites: Set[str] = {str(img.get("site_id", img.get("id"))) for img in images}
    return {
        "valid": True,
        "status": "READY",
        "image_count": len(images),
        "annotation_count": len(annotations),
        "site_count": len(sites),
        "categories": categories,
    }


def check_no_site_leakage(train_coco: Path, val_coco: Path, test_coco: Path) -> List[str]:
    def _sites(p: Path) -> Set[str]:
        if not p.exists():
            return set()
        d = json.loads(p.read_text(encoding="utf-8"))
        return {str(img["site_id"]) for img in d.get("images", []) if img.get("site_id")}

    tr, va, te = _sites(train_coco), _sites(val_coco), _sites(test_coco)
    overlaps = []
    if tr & va:
        overlaps.append(f"train/val site overlap: {sorted(tr & va)}")
    if tr & te:
        overlaps.append(f"train/test site overlap: {sorted(tr & te)}")
    if va & te:
        overlaps.append(f"val/test site overlap: {sorted(va & te)}")
    return overlaps


def convert_yolo_to_coco(images_dir: Path, labels_dir: Path, output_json: Path, image_size: tuple[int, int]) -> Dict[str, Any]:
    w, h = image_size
    images = []
    annotations = []
    ann_id = 1
    for img_idx, img_path in enumerate(sorted(images_dir.glob("*")), start=1):
        if img_path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".tif", ".tiff"}:
            continue
        images.append({"id": img_idx, "file_name": img_path.name, "width": w, "height": h})
        lbl_path = labels_dir / f"{img_path.stem}.txt"
        if lbl_path.exists():
            for line in lbl_path.read_text(encoding="utf-8").splitlines():
                parts = line.strip().split()
                if len(parts) < 5:
                    continue
                cls_id = int(parts[0])
                cx, cy, bw, bh = [float(x) for x in parts[1:5]]
                x1 = (cx - bw / 2.0) * w
                y1 = (cy - bh / 2.0) * h
                annotations.append({
                    "id": ann_id,
                    "image_id": img_idx,
                    "category_id": cls_id,
                    "bbox": [round(x1, 2), round(y1, 2), round(bw * w, 2), round(bh * h, 2)],
                    "area": round((bw * w) * (bh * h), 2),
                    "iscrowd": 0,
                })
                ann_id += 1
    coco = {
        "images": images,
        "annotations": annotations,
        "categories": [{"id": k, "name": v} for k, v in TREE_CLASS_ID_TO_NAME.items()],
    }
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(coco, indent=2), encoding="utf-8")
    return {"images": len(images), "annotations": len(annotations)}
