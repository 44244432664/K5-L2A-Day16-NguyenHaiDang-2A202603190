"""Rank the approved pool, then freeze method, rank and sample_id before CP4."""
import argparse
import csv
import hashlib
import io
import json
import random
from pathlib import Path

import torch
from PIL import Image

from run_dev import load_detector, near_miss_score


def csv_text(header, rows):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return buffer.getvalue()


def score_image(data, model, transform):
    with Image.open(io.BytesIO(data)) as image:
        prediction = model([transform(image.convert("RGB"))])[0]
    person = prediction["labels"] == 1
    return near_miss_score(prediction["boxes"][person], prediction["scores"][person])


def demo():
    evidence = Path("evidence")
    with (evidence / "pool_scores.csv").open(encoding="utf-8", newline="") as file:
        expected = {r["sample_id"]: float(r["near_miss_score"]) for r in csv.DictReader(file)}
    model, transform = load_detector()
    with torch.inference_mode():
        for image_id in ("a8852b93fac788d4", "465cc20ecb9331de", "8af0b106463da353"):
            score = score_image((evidence / (image_id + ".jpg")).read_bytes(), model, transform)
            if abs(score - expected["oi-" + image_id]) > 1e-6:
                raise ValueError(f"Score differs from CP3: {image_id}")
            print(f"{image_id}  {score:.6f}")


def main():
    protocol = json.loads(Path("submission.json").read_text(encoding="utf-8-sig"))["protocol"]
    k = protocol["k"]
    with open("data_manifest.csv", encoding="utf-8-sig", newline="") as file:
        pool = {r["source_item_id"]: r for r in csv.DictReader(file)
                if r["role"] == "pool" and r["rights_status"] == "allowed"}
    ids = Path("dataset/pool_image_ids.txt").read_text(encoding="utf-8-sig").splitlines()
    if len(ids) != len(pool) or set(ids) != {"validation/" + i for i in pool}:
        raise ValueError("Candidate IDs differ from the approved manifest")

    model, transform = load_detector()
    ranked = []
    with torch.inference_mode():
        for image_id, row in pool.items():
            path = Path("dataset/images_pool") / (image_id + ".jpg")
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != row["checksum"]:
                raise ValueError(f"Thumbnail checksum mismatch: {image_id}")
            score = score_image(data, model, transform)
            ranked.append((row["sample_id"], score))
    ranked.sort(key=lambda item: (-item[1], item[0]))
    proposed = [item[0] for item in ranked[:k]]
    population = sorted(item[0] for item in ranked)
    baseline = random.Random(protocol["baseline"]["seed"]).sample(population, k)
    selection = [(method, str(rank), sample_id)
                 for method, samples in (("baseline", baseline), ("proposed", proposed))
                 for rank, sample_id in enumerate(samples, 1)]
    path = Path("evidence/selected.csv")
    with path.open(encoding="utf-8-sig", newline="") as file:
        existing = [(r["method"], r["rank"], r["sample_id"]) for r in csv.DictReader(file)]
    if existing and existing != selection:
        raise ValueError("Selection differs from the existing lock")
    score_path = Path("evidence/pool_scores.csv")
    scores = csv_text(["sample_id", "near_miss_score"], ranked)
    if score_path.exists() and score_path.read_text(encoding="utf-8-sig") != scores:
        raise ValueError("Scores differ from the saved ranking")
    if not score_path.exists():
        score_path.write_bytes(scores.encode())
    if not existing:
        header = ["method", "rank", "sample_id", "verified", "reference"]
        frozen = csv_text(header, [(*row, "", "") for row in selection])
        temp = path.with_suffix(".tmp")
        temp.write_bytes(frozen.encode())
        temp.replace(path)
    key = csv_text(["method", "rank", "sample_id"], selection)
    print("Selection SHA-256:", hashlib.sha256(key.encode()).hexdigest())
    print("Overlap:", sorted(set(proposed) & set(baseline)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="replay the three report images")
    if parser.parse_args().demo:
        demo()
    else:
        main()
