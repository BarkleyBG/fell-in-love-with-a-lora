"""Generate ControlNet depth maps for selected keyframes.

Uses the Depth Anything model via the transformers pipeline API.
Reads frame IDs from keyframes.csv, outputs depth maps to data/depth_maps/.
"""

import argparse
import csv
import sys
import time
from pathlib import Path

import torch
from PIL import Image
from transformers import pipeline

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.config import load_config
from src.utils.paths import ensure_dir, resolve_path


def main():
    config = load_config()
    dc = config["depth"]
    fc = config["frames"]

    parser = argparse.ArgumentParser(description="Generate depth maps for keyframes")
    parser.add_argument("--csv", default=dc["input_csv"], help="Keyframes CSV path")
    parser.add_argument("--output-dir", default=dc["output_dir"], help="Depth map output dir")
    parser.add_argument("--model", default=dc["model"], help="Depth estimation model")
    args = parser.parse_args()

    csv_path = resolve_path(args.csv)
    output_dir = resolve_path(args.output_dir)
    frames_dir = resolve_path(fc["output_dir"])

    if not csv_path.exists():
        print(f"Keyframes CSV not found: {csv_path}")
        print("Run select_keyframes.py first.")
        sys.exit(1)

    # Read frame IDs
    with open(csv_path) as f:
        reader = csv.DictReader(f)
        frame_ids = [row["frame_id"] for row in reader]

    print(f"Processing {len(frame_ids)} keyframes")

    # Set up device
    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cpu":
        print("Warning: running on CPU — this will be slow (~5-10s per frame)")
    else:
        print(f"Using CUDA: {torch.cuda.get_device_name()}")

    # Load model
    print(f"Loading model: {args.model}")
    depth_pipe = pipeline("depth-estimation", model=args.model, device=device)

    ensure_dir(output_dir)

    start_time = time.time()
    for i, fid in enumerate(frame_ids):
        frame_path = frames_dir / f"frame_{fid}.png"
        if not frame_path.exists():
            print(f"  Skipping frame_{fid}.png — not found")
            continue

        output_path = output_dir / f"frame_{fid}_depth.png"
        if output_path.exists():
            print(f"  [{i+1}/{len(frame_ids)}] frame_{fid} — already exists, skipping")
            continue

        image = Image.open(frame_path)
        result = depth_pipe(image)
        depth_map = result["depth"]

        # Ensure same dimensions as input
        if depth_map.size != image.size:
            depth_map = depth_map.resize(image.size, Image.BILINEAR)

        depth_map.save(output_path)

        elapsed = time.time() - start_time
        per_frame = elapsed / (i + 1)
        remaining = per_frame * (len(frame_ids) - i - 1)
        print(f"  [{i+1}/{len(frame_ids)}] frame_{fid} — {per_frame:.1f}s/frame, ~{remaining:.0f}s remaining")

    total = time.time() - start_time
    print(f"\nDone: {len(frame_ids)} depth maps in {total:.1f}s")


if __name__ == "__main__":
    main()
