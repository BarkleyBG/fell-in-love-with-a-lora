# fell-in-love-with-a-lora

Recreating the White Stripes' "Fell In Love With a Girl" Lego stop-motion music video with AI-generated realism using LoRA fine-tuning.

**Concept:** Take the iconic Lego stop-motion video, extract key frames, and generate photorealistic counterparts using Stable Diffusion XL with ControlNet depth conditioning and custom LoRA models trained on Jack and Meg White. The final output is a 30-second side-by-side MP4 — Lego original on the left, AI-generated realistic version on the right.

See [PLAN.md](PLAN.md) for the full phased implementation plan.

## Stack

- **Image generation:** SDXL Base 1.0 + SDXL Refiner
- **Pose/composition:** ControlNet with Depth preprocessor
- **Likeness:** Separate LoRA fine-tunes for Jack White and Meg White
- **Frame interpolation:** RIFE / FILM
- **Video assembly:** ffmpeg
- **Compute:** Google Colab → RunPod A100 for LoRA training
- **Storage:** Google Drive (`MyDrive/projects/fell-in-love-with-a-lora/`)

## Quick Start — Google Colab (recommended)

The project is designed to run on Colab with all large data stored in Google Drive.

1. Open **`notebooks/colab_setup.ipynb`** in Google Colab
2. Set the runtime to GPU: *Runtime → Change runtime type → GPU*
3. Run all setup cells — mounts Drive, clones repo, installs deps, creates directories
4. Run the pipeline step cells at the bottom of the notebook

**GPU tiers:**

| Phase | Task | Free T4 (16 GB) |
|---|---|---|
| 1 | Source processing, depth maps | Works |
| 1 | SDXL test pipeline | Works (~5 min/frame) |
| 2 | LoRA training | Needs Colab Pro+ or RunPod A100 |

For the single-frame validation notebook: `notebooks/test_pipeline.ipynb`

## Local Setup (alternative)

```bash
git clone https://github.com/barkleybg/fell-in-love-with-a-lora.git
cd fell-in-love-with-a-lora
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

**CUDA (GPU) support:** The `torch` package from PyPI is CPU-only. Install the CUDA build separately:

```bash
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

You'll also need **ffmpeg** and **yt-dlp** on your PATH.

```bash
python scripts/download_source.py
python scripts/extract_frames.py
python scripts/select_keyframes.py
python scripts/generate_depth_maps.py
python scripts/test_pipeline.py
```

## Project Status

- [x] Phase 1 — Source Processing & Pipeline Validation
- [ ] Phase 2 — LoRA Training
- [ ] Phase 3 — Batch Key Frame Generation
- [ ] Phase 4 — Interpolation & Video Assembly
- [ ] Phase 5 — Polish

## License

MIT
