# CLAUDE.md

## Project
Recreate 30 seconds of the White Stripes' "Fell In Love With a Girl" Lego stop-motion music video as a side-by-side MP4: original on left, AI-generated realistic version on right. Portfolio piece for ML/image generation skills.

## Stack
SDXL Base 1.0 + ControlNet (Depth) + per-member LoRAs + RIFE/FILM interpolation + ffmpeg

## Directory Structure
- `config/pipeline.yaml` — all tunable parameters (models, paths, thresholds, generation settings)
- `src/utils/config.py` — loads pipeline.yaml, merges argparse overrides
- `src/utils/paths.py` — project_root(), drive_root(), is_colab(), ensure_dir(), resolve_path()
- `scripts/` — one CLI script per pipeline step, each reads config as defaults + argparse overrides
- `notebooks/` — Colab notebooks; `colab_setup.ipynb` is the session entry point
- `data/` — gitignored; frames, depth maps, generated images, training data
- `keyframes.csv` — at repo root, tracked in git (manual annotations)
- `output/` — gitignored; final video and test outputs

## Google Colab / Google Drive
- Default compute: Google Colab; default storage: Google Drive
- Drive root: `/content/drive/MyDrive/projects/fell-in-love-with-a-lora/`
- `resolve_path("data/...")` and `resolve_path("output/...")` automatically point to Drive on Colab
- Everything else (config/, src/, scripts/, keyframes.csv) stays in the cloned repo
- Override Drive path with `DRIVE_ROOT` env var if needed
- Entry point: open `notebooks/colab_setup.ipynb` in Colab at the start of each session

## Conventions
- Scripts read `config/pipeline.yaml` as defaults, accept argparse overrides for key params
- All paths relative to project root, resolved via `src.utils.paths.resolve_path()`
- Frame naming: `frame_XXXXX.png` (5-digit zero-padded)
- Depth map naming: `frame_XXXXX_depth.png`
- Python 3.10+, use `pathlib.Path` not `os.path`
- Scripts are idempotent — check if output exists before regenerating

## Common Commands
```
python scripts/download_source.py
python scripts/extract_frames.py
python scripts/select_keyframes.py
python scripts/generate_depth_maps.py
python scripts/test_pipeline.py --frame-id 00042
```

## Current Phase
Phase 1 — Source Processing & Pipeline Validation
