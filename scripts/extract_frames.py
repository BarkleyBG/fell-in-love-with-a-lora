"""Extract frames from source video using ffmpeg."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.config import load_config
from src.utils.paths import ensure_dir, resolve_path


def probe_video(video_path: Path) -> dict:
    """Get video metadata via ffprobe."""
    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_streams", "-show_format",
        str(video_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def get_video_info(probe_data: dict) -> tuple[float, float]:
    """Extract FPS and duration from ffprobe output."""
    video_stream = next(
        s for s in probe_data["streams"] if s["codec_type"] == "video"
    )
    # FPS from r_frame_rate (e.g. "30000/1001" or "24/1")
    num, den = map(int, video_stream["r_frame_rate"].split("/"))
    fps = num / den

    duration = float(probe_data["format"]["duration"])
    return fps, duration


def main():
    config = load_config()
    fc = config["frames"]
    sc = config["source"]

    parser = argparse.ArgumentParser(description="Extract frames from source video")
    parser.add_argument("--input", default=sc["output_path"], help="Source video path")
    parser.add_argument("--output-dir", default=fc["output_dir"], help="Output directory")
    parser.add_argument("--start", type=float, default=fc.get("start_time"),
                        help="Start time in seconds")
    parser.add_argument("--duration", type=float, default=fc.get("duration"),
                        help="Duration in seconds")
    args = parser.parse_args()

    video_path = resolve_path(args.input)
    output_dir = resolve_path(args.output_dir)

    if not video_path.exists():
        print(f"Source video not found: {video_path}")
        print("Run download_source.py first.")
        sys.exit(1)

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("ffmpeg/ffprobe not found. Install ffmpeg first.")
        sys.exit(1)

    # Probe video
    probe_data = probe_video(video_path)
    fps, total_duration = get_video_info(probe_data)
    duration = args.duration or total_duration
    expected_frames = int(fps * duration)

    print(f"Source: {video_path}")
    print(f"FPS: {fps:.2f}, Total duration: {total_duration:.2f}s")
    print(f"Extracting: {duration:.1f}s (~{expected_frames} frames)")

    ensure_dir(output_dir)

    # Build ffmpeg command
    cmd = ["ffmpeg", "-y", "-i", str(video_path)]
    if args.start is not None:
        cmd += ["-ss", str(args.start)]
    if args.duration is not None:
        cmd += ["-t", str(args.duration)]
    # Force constant frame rate to handle VFR sources
    cmd += ["-vsync", "cfr", "-r", str(fps)]
    cmd += [str(output_dir / fc["format"])]

    subprocess.run(cmd, check=True)

    # Count extracted frames
    frame_files = sorted(output_dir.glob("frame_*.png"))
    print(f"Extracted {len(frame_files)} frames to {output_dir}")

    # Save metadata for downstream scripts
    metadata = {"fps": fps, "duration": duration, "frame_count": len(frame_files)}
    metadata_path = output_dir / "metadata.json"
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)
    print(f"Metadata saved to {metadata_path}")


if __name__ == "__main__":
    main()
