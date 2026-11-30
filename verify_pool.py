"""Verify only the frozen CP3 selection against the Open Images validation boxes."""
import csv
import hashlib
from collections import defaultdict
from pathlib import Path

import torch
from PIL import Image

from run_dev import load_detector, matched_small_boxes, near_miss_score
from run_pool import csv_text


def read_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def main():
    evidence = Path("evidence")
    dataset = Path("dataset")
    selected_path = evidence / "selected.csv"
    selected = read_rows(selected_path)
    fields = ["method", "rank", "sample_id"]
    key = csv_text(fields, ([r[k] for k in fields] for r in selected))
    if hashlib.sha256(key.encode()).hexdigest() != "853ee22ccb245a10cb754b739bb46e0c63e7474bf8df8644ef458f1ab462f3a5":
        raise ValueError("CP3 selection lock mismatch")
    manifest = {r["sample_id"]: r for r in read_rows(dataset / "pool_manifest.csv")
                if r["role"] == "pool" and r["rights_status"] == "allowed"}
    samples = {r["sample_id"]: manifest[r["sample_id"]] for r in selected}
    source_ids = {r["source_item_id"] for r in samples.values()}
    gt = defaultdict(list)
    with (dataset / "ground_truth_holdout/validation-annotations-bbox.csv").open(
            encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            if (row["ImageID"] in source_ids and row["LabelName"] == "/m/01g317"
                    and row["IsGroupOf"] == row["IsDepiction"] == "0"):
                gt[row["ImageID"]].append([float(row[k]) for k in ("XMin", "YMin", "XMax", "YMax")])

    scores = {r["sample_id"]: float(r["near_miss_score"]) for r in read_rows(evidence / "pool_scores.csv")}
    model, transform = load_detector()
    results = []
    outcomes = {}
    with torch.inference_mode():
        for sample_id, row in sorted(samples.items()):
            path = dataset / row["image_file"].replace("\\", "/")
            if hashlib.sha256(path.read_bytes()).hexdigest() != row["checksum"]:
                raise ValueError(f"Thumbnail checksum mismatch: {sample_id}")
            with Image.open(path) as image:
                w, h = image.size
                pred = model([transform(image.convert("RGB"))])[0]
            person = pred["labels"] == 1
            boxes, conf = pred["boxes"][person], pred["scores"][person]
            if abs(near_miss_score(boxes, conf) - scores[sample_id]) > 1e-6:
                raise ValueError(f"Prediction differs from CP3: {sample_id}")
            rotation = float(row["rotation_degrees"])
            if rotation not in (0, 270):
                raise ValueError(f"Unexpected rotation: {rotation}")
            small = []
            people = gt[row["source_item_id"]]
            for xmin, ymin, xmax, ymax in people:
                if rotation == 270:
                    xmin, ymin, xmax, ymax = 1-ymax, xmin, 1-ymin, xmax
                if (ymax - ymin) * h < 32:
                    small.append([xmin*w, ymin*h, xmax*w, ymax*h])
            truth = torch.tensor(small, dtype=torch.float32).reshape(-1, 4)
            matched = matched_small_boxes(boxes[conf >= 0.30], truth)
            missed = len(small) - len(matched)
            outcomes[sample_id] = (str(missed > 0).lower(), f"evidence/verification.csv#L{len(results)+2}")
            results.append([sample_id, len(people), len(small), len(matched), missed])
    audit = csv_text(["sample_id", "eligible_person_gt", "small_gt", "matched", "missed"], results)
    (evidence / "verification.csv").write_bytes(audit.encode())
    for r in selected:
        r["verified"], r["reference"] = outcomes[r["sample_id"]]
    temp = selected_path.with_suffix(".tmp")
    temp.write_bytes(csv_text(list(selected[0]), (r.values() for r in selected)).encode())
    temp.replace(selected_path)


if __name__ == "__main__":
    main()
