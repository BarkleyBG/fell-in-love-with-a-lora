"""Download the source music video using yt-dlp.

Local usage:
    python scripts/download_source.py

Google Colab + Google Drive usage:
    python scripts/download_source.py --gdrive
    # Mounts Drive automatically and saves to:
    # /content/drive/MyDrive/fell-in-love-with-a-lora/data/source/source.mp4
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

# Allow running from repo root: python scripts/download_source.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.config import load_config
from src.utils.paths import ensure_dir, resolve_path

GDRIVE_OUTPUT = "/content/drive/MyDrive/fell-in-love-with-a-lora/data/source/source.mp4"


def mount_gdrive(mount_point: str = "/content/drive") -> None:
    """Mount Google Drive. Only works inside Google Colab."""
    try:
        from google.colab import drive  # type: ignore
        drive.mount(mount_point)
    except ImportError:
        print("Error: --gdrive requires Google Colab (google.colab not found).")
        sys.exit(1)


def main():
    config = load_config()
    sc = config["source"]

    parser = argparse.ArgumentParser(description="Download source video via yt-dlp")
    parser.add_argument("--url", default=sc["url"], help="YouTube URL")
    parser.add_argument("--output", default=sc["output_path"], help="Output file path (local)")
    parser.add_argument(
        "--gdrive",
        action="store_true",
        help="Mount Google Drive and save to MyDrive/fell-in-love-with-a-lora/...",
    )
    args = parser.parse_args()

    if args.gdrive:
        mount_gdrive()
        output = Path(GDRIVE_OUTPUT)
    else:
        output = resolve_path(args.output)

    if output.exists():
        print(f"Already downloaded: {output} ({output.stat().st_size / 1e6:.1f} MB)")
        return

    if not shutil.which("yt-dlp"):
        print("yt-dlp not found. Install it with: pip install yt-dlp")
        sys.exit(1)

    ensure_dir(output.parent)

    cmd = [
        "yt-dlp",
        "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]",
        "--merge-output-format", "mp4",
        "-o", str(output),
        args.url,
    ]

    print(f"Downloading: {args.url}")
    print(f"Output: {output}")

    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"\nDownload failed (exit code {e.returncode}).")
        print(f"Try listing available formats: yt-dlp -F {args.url}")
        sys.exit(1)

    if output.exists():
        size_mb = output.stat().st_size / 1e6
        print(f"Done: {output} ({size_mb:.1f} MB)")
    else:
        print("Error: output file not found after download.")
        sys.exit(1)


if __name__ == "__main__":
    main()
