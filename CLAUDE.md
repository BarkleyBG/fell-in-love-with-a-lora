# CLAUDE.md

## Project
Recreate 30 seconds of the White Stripes' "Fell In Love With a Girl" Lego stop-motion music video as a side-by-side MP4: original on left, AI-generated realistic version on right. Portfolio piece for ML/image generation skills.

## Stack
SDXL Base 1.0 + ControlNet (Depth) + per-member LoRAs + RIFE/FILM interpolation + ffmpeg

## Directory Structure
- `config/pipeline.yaml` — all tunable parameters (models, paths, thresholds, generation settings)
- `src/utils/config.py` — loads pipeline.yaml, merges argparse overrides
- `src/utils/paths.py` — project_root(), ensure_dir(), resolve_path()
- `scripts/` — one CLI script per pipeline step, each reads config as defaults + argparse overrides
- `notebooks/` — Colab-friendly notebooks
- `data/` — gitignored; frames, depth maps, generated images, training data
- `data/keyframes.csv` — tracked in git (manual annotations)
- `output/` — gitignored; final video and test outputs

## Conventions
- Scripts read `config/pipeline.yaml` as defaults, accept argparse overrides for key params
- All paths relative to project root, resolved via `src.utils.paths.resolve_path()`
- Frame naming: `frame_XXXXX.png` (5-digit zero-padded)
- Depth map naming: `frame_XXXXX_depth.png`
- Python 3.10+, use `pathlib.Path` not `os.path`
- Scripts are idempotent — check if output exists before regenerating

## Common Commands
```
# Local
python scripts/download_source.py

# Google Colab — mounts Drive, saves to MyDrive/fell-in-love-with-a-lora/data/source/source.mp4
python scripts/download_source.py --gdrive

python scripts/extract_frames.py
python scripts/select_keyframes.py
python scripts/generate_depth_maps.py
python scripts/test_pipeline.py --frame-id 00042
```

## Current Phase
Phase 1 — Source Processing & Pipeline Validation
