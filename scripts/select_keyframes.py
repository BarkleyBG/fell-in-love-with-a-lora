"""Detect scene cuts and select keyframes for generation.

Uses HSV histogram comparison between consecutive frames to find cuts.
For each segment between cuts, selects first frame, last frame, and
midpoint if the segment has significant length.

Outputs:
  - keyframes.csv: selected frames with columns for manual annotation
  - cut_scores.csv: per-frame difference scores for threshold tuning
"""

import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.config import load_config
from src.utils.paths import resolve_path


def compute_histogram_diff(frame_a: np.ndarray, frame_b: np.ndarray) -> float:
    """Compute normalized histogram difference between two frames (HSV)."""
    hsv_a = cv2.cvtColor(frame_a, cv2.COLOR_BGR2HSV)
    hsv_b = cv2.cvtColor(frame_b, cv2.COLOR_BGR2HSV)

    score = 0.0
    for channel in range(3):
        hist_a = cv2.calcHist([hsv_a], [channel], None, [256], [0, 256])
        hist_b = cv2.calcHist([hsv_b], [channel], None, [256], [0, 256])
        cv2.normalize(hist_a, hist_a)
        cv2.normalize(hist_b, hist_b)
        # correlation: 1.0 = identical, -1.0 = inverse
        corr = cv2.compareHist(hist_a, hist_b, cv2.HISTCMP_CORREL)
        score += (1.0 - corr)

    return score / 3.0  # average across channels


def detect_cuts(
    frames_dir: Path,
    threshold: float,
    min_gap: int,
) -> tuple[list[int], list[tuple[int, float]]]:
    """Detect scene cuts. Returns (cut_indices, all_scores)."""
    frame_files = sorted(frames_dir.glob("frame_*.png"))
    if len(frame_files) < 2:
        print(f"Only {len(frame_files)} frames found — nothing to compare.")
        sys.exit(1)

    all_scores = []
    raw_cuts = []

    prev_frame = cv2.imread(str(frame_files[0]))
    for i in range(1, len(frame_files)):
        curr_frame = cv2.imread(str(frame_files[i]))
        diff = compute_histogram_diff(prev_frame, curr_frame)
        frame_num = int(frame_files[i].stem.split("_")[1])
        all_scores.append((frame_num, diff))

        if diff > threshold:
            raw_cuts.append((frame_num, diff))

        prev_frame = curr_frame

        if i % 100 == 0:
            print(f"  Compared {i}/{len(frame_files) - 1} frame pairs...")

    # Debounce: keep only the strongest cut within each min_gap window
    cuts = []
    for frame_num, score in sorted(raw_cuts, key=lambda x: -x[1]):
        if all(abs(frame_num - c) >= min_gap for c in cuts):
            cuts.append(frame_num)
    cuts.sort()

    return cuts, all_scores


def select_keyframes(
    cuts: list[int],
    first_frame: int,
    last_frame: int,
    midpoint_threshold: int = 10,
) -> list[int]:
    """Select keyframes: first/last of each segment, plus midpoint if long."""
    # Build segments from cuts
    boundaries = [first_frame] + cuts + [last_frame]
    keyframes = set()

    for i in range(len(boundaries) - 1):
        seg_start = boundaries[i]
        seg_end = boundaries[i + 1]
        keyframes.add(seg_start)
        keyframes.add(seg_end)
        if (seg_end - seg_start) > midpoint_threshold:
            keyframes.add((seg_start + seg_end) // 2)

    return sorted(keyframes)


def main():
    config = load_config()
    kc = config["keyframes"]

    parser = argparse.ArgumentParser(description="Detect scene cuts and select keyframes")
    parser.add_argument("--frames-dir", default=config["frames"]["output_dir"])
    parser.add_argument("--output-csv", default=kc["output_csv"])
    parser.add_argument("--threshold", type=float, default=kc["histogram_threshold"])
    parser.add_argument("--target-count", type=int, default=kc["target_count"])
    args = parser.parse_args()

    frames_dir = resolve_path(args.frames_dir)
    output_csv = resolve_path(args.output_csv)
    cut_scores_csv = resolve_path(kc["cut_scores_csv"])

    # Load FPS from metadata
    metadata_path = frames_dir / "metadata.json"
    if metadata_path.exists():
        with open(metadata_path) as f:
            fps = json.load(f)["fps"]
    else:
        print("Warning: metadata.json not found, assuming 24 fps")
        fps = 24.0

    frame_files = sorted(frames_dir.glob("frame_*.png"))
    first_frame = int(frame_files[0].stem.split("_")[1])
    last_frame = int(frame_files[-1].stem.split("_")[1])

    print(f"Analyzing {len(frame_files)} frames (threshold={args.threshold})...")
    cuts, all_scores = detect_cuts(frames_dir, args.threshold, kc["min_frames_between_cuts"])
    print(f"Detected {len(cuts)} scene cuts")

    keyframes = select_keyframes(cuts, first_frame, last_frame)
    print(f"Selected {len(keyframes)} keyframes")

    # Suggest threshold adjustment
    if len(keyframes) < args.target_count * 0.5:
        print(f"\n  Tip: only {len(keyframes)} keyframes (target ~{args.target_count}).")
        print(f"  Try lowering --threshold below {args.threshold}")
    elif len(keyframes) > args.target_count * 1.5:
        print(f"\n  Tip: {len(keyframes)} keyframes (target ~{args.target_count}).")
        print(f"  Try raising --threshold above {args.threshold}")

    # Write keyframes.csv
    with open(output_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["frame_id", "timestamp", "subject", "shot_type", "props", "notes"])
        for fid in keyframes:
            timestamp = f"{fid / fps:.3f}"
            writer.writerow([f"{fid:05d}", timestamp, "", "", "", ""])
    print(f"Keyframes CSV: {output_csv}")

    # Write cut_scores.csv for threshold tuning
    with open(cut_scores_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["frame_id", "diff_score"])
        for frame_num, score in all_scores:
            writer.writerow([f"{frame_num:05d}", f"{score:.6f}"])
    print(f"Cut scores CSV: {cut_scores_csv}")


if __name__ == "__main__":
    main()
