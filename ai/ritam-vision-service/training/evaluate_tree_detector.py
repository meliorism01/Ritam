import math
from typing import Any, Dict, List
import numpy as np

from app.models.rtdetr_detector import compute_iou_xyxy


def evaluate_detection_and_counting(
    predictions_by_image: Dict[str, List[Dict[str, Any]]],
    ground_truth_by_image: Dict[str, List[Dict[str, Any]]],
    iou_threshold: float = 0.50,
) -> Dict[str, Any]:
    if not ground_truth_by_image:
        return {"status": "BLOCKED_BY_DATASET", "reason": "No ground-truth annotations available."}

    tp = 0
    fp = 0
    fn = 0
    abs_errors: List[float] = []
    sq_errors: List[float] = []
    total_gt = 0
    total_pred = 0

    for img_id, gts in ground_truth_by_image.items():
        preds = sorted(predictions_by_image.get(img_id, []), key=lambda d: -float(d["confidence"]))
        matched_gt = set()
        for p in preds:
            best_iou = 0.0
            best_idx = -1
            for gi, g in enumerate(gts):
                if gi in matched_gt or g.get("class_name") != p.get("class_name"):
                    continue
                iou = compute_iou_xyxy(p["bbox_xyxy"], g["bbox_xyxy"])
                if iou >= iou_threshold and iou > best_iou:
                    best_iou = iou
                    best_idx = gi
            if best_idx >= 0:
                matched_gt.add(best_idx)
                tp += 1
            else:
                fp += 1
        fn += len(gts) - len(matched_gt)
        err = abs(len(preds) - len(gts))
        abs_errors.append(err)
        sq_errors.append(err * err)
        total_gt += len(gts)
        total_pred += len(preds)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    mae = sum(abs_errors) / len(abs_errors) if abs_errors else 0.0
    rmse = math.sqrt(sum(sq_errors) / len(sq_errors)) if sq_errors else 0.0
    count_err_pct = abs(total_pred - total_gt) * 100.0 / total_gt if total_gt > 0 else 0.0

    return {
        "status": "EVALUATED",
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "count_error_pct": round(count_err_pct, 2),
        "tp": tp,
        "fp": fp,
        "fn": fn,
    }


def compute_mask_iou_and_dice(pred_mask: np.ndarray, gt_mask: np.ndarray) -> Dict[str, float]:
    pred = pred_mask.astype(bool)
    gt = gt_mask.astype(bool)
    inter = int(np.logical_and(pred, gt).sum())
    union = int(np.logical_or(pred, gt).sum())
    denom = int(pred.sum()) + int(gt.sum())
    return {
        "iou": round(inter / union, 4) if union > 0 else 0.0,
        "dice": round((2.0 * inter) / denom, 4) if denom > 0 else 0.0,
    }
