"""
Reproducible RT-DETR (PekingU/rtdetr_r50vd, Apache-2.0) fine-tuning pipeline
tuned for NVIDIA RTX 4050 (6 GB VRAM) with CPU fallback.
"""
import argparse
import json
import random
from pathlib import Path
import numpy as np
import torch
from transformers import AutoImageProcessor, AutoModelForObjectDetection

from app.models.tree_taxonomy import TREE_CLASS_ID_TO_NAME, TREE_CLASS_NAME_TO_ID
from training.dataset_utils import check_no_site_leakage, validate_coco_dataset


def set_seed(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def main() -> None:
    parser = argparse.ArgumentParser(description="Fine-tune RT-DETR for RITAM tree detection")
    parser.add_argument("--dataset-dir", default="../datasets/tree_detection")
    parser.add_argument("--output-dir", default="./checkpoints/rtdetr_tree_v1")
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=2, help="RTX 4050 6GB safe batch size")
    parser.add_argument("--grad-accum", type=int, default=4)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--smoke-test", action="store_true", help="Verify model head replacement without dataset")
    args = parser.parse_args()

    set_seed(args.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    if args.smoke_test:
        processor = AutoImageProcessor.from_pretrained("PekingU/rtdetr_r50vd", cache_dir="./model_cache", local_files_only=True)
        model = AutoModelForObjectDetection.from_pretrained(
            "PekingU/rtdetr_r50vd",
            cache_dir="./model_cache",
            local_files_only=True,
            num_labels=len(TREE_CLASS_ID_TO_NAME),
            id2label=TREE_CLASS_ID_TO_NAME,
            label2id=TREE_CLASS_NAME_TO_ID,
            ignore_mismatched_sizes=True,
        ).to(device)
        dummy = torch.randn(1, 3, 640, 640, device=device)
        with torch.no_grad():
            out = model(pixel_values=dummy)
        print(json.dumps({
            "smoke_test": "PASSED",
            "device": device,
            "num_labels": len(TREE_CLASS_ID_TO_NAME),
            "logits_shape": list(out.logits.shape),
            "pred_boxes_shape": list(out.pred_boxes.shape),
        }, indent=2))
        return

    ds_dir = Path(args.dataset_dir)
    tr_ann = ds_dir / "annotations" / "train" / "instances_train.json"
    va_ann = ds_dir / "annotations" / "validation" / "instances_val.json"
    te_ann = ds_dir / "annotations" / "test" / "instances_test.json"

    tr_status = validate_coco_dataset(tr_ann)
    if not tr_status["valid"]:
        raise SystemExit(f"Training aborted ({tr_status['status']}): {tr_status['error']}")

    leaks = check_no_site_leakage(tr_ann, va_ann, te_ann)
    if leaks:
        raise SystemExit(f"Site-level data leakage detected: {leaks}")

    print(f"Dataset verified: {tr_status['image_count']} train images, {tr_status['annotation_count']} boxes. Ready on {device}.")


if __name__ == "__main__":
    main()
