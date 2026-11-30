"""Run CP2 from the repository root on the prepared dev thumbnails and labels."""
import csv
from collections import defaultdict
from pathlib import Path

import torch
from PIL import Image
from torchvision.models.detection import (
    SSDLite320_MobileNet_V3_Large_Weights,
    ssdlite320_mobilenet_v3_large,
)
from torchvision.ops import box_iou


def load_detector():
    torch.set_num_threads(min(4, torch.get_num_threads()))
    weights = SSDLite320_MobileNet_V3_Large_Weights.COCO_V1
    model = ssdlite320_mobilenet_v3_large(weights=weights, score_thresh=0.05).eval()
    transform = weights.transforms()
    return model, transform


def near_miss_score(boxes, scores):
    near = (scores >= 0.05) & (scores < 0.30) & (boxes[:, 3] - boxes[:, 1] < 32)
    return scores[near].max().item() if near.any() else 0.0


def matched_small_boxes(accepted, truth):
    overlaps = box_iou(accepted, truth)
    matched = set()
    for ious in overlaps:
        if not len(truth):
            break
        for j in matched:
            ious[j] = -1
        best = int(ious.argmax())
        if ious[best] >= 0.50:
            matched.add(best)
    return matched


def main():
    dataset = Path("dataset")
    ids = [line.split("/")[-1] for line in
           (dataset / "dev_image_ids.txt").read_text(encoding="utf-8-sig").splitlines()]
    with open("data_manifest.csv", encoding="utf-8-sig", newline="") as file:
        approved = {r["source_item_id"] for r in csv.DictReader(file)
                    if r["role"] == "dev" and r["rights_status"] == "allowed"}
    if len(ids) != len(approved) or set(ids) != approved:
        raise ValueError("Dev IDs must match the approved manifest")

    labels = defaultdict(list)
    with (dataset / "dev_person_boxes_active_oriented.csv").open(encoding="utf-8-sig", newline="") as file:
        for r in csv.DictReader(file):
            if (r["LabelName"] == "/m/01g317" and r["IsGroupOf"] == r["IsDepiction"] == "0"
                    and r["small_person_oriented_lt32px"] == "true"):
                labels[r["ImageID"]].append([float(r[name + "_oriented"]) for name in
                                             ("XMin", "YMin", "XMax", "YMax")])

    model, transform = load_detector()
    rows = []
    with torch.inference_mode():
        for image_id in ids:
            with Image.open(dataset / "images_dev" / (image_id + ".jpg")) as image:
                width, height = image.size
                result = model([transform(image.convert("RGB"))])[0]
            person = result["labels"] == 1
            boxes, scores = result["boxes"][person], result["scores"][person]
            score = near_miss_score(boxes, scores)
            truth = torch.tensor(labels[image_id], dtype=torch.float32).reshape(-1, 4)
            truth *= torch.tensor([width, height, width, height])
            accepted = boxes[scores >= 0.30]  # Torchvision returns detections in score order.
            matched = matched_small_boxes(accepted, truth)
            rows.append(dict(sample_id="oi-" + image_id, near_miss_score=score,
                             small_gt=len(truth), matched=len(matched),
                             missed=len(truth) - len(matched)))
    rows.sort(key=lambda row: (-row["near_miss_score"], row["sample_id"]))
    with open("evidence/dev_results.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} dev images; {sum(r['missed'] > 0 for r in rows)} with missed GT")


if __name__ == "__main__":
    main()
