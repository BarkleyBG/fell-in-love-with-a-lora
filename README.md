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
- **Compute:** Google Colab (free tier) → RunPod A100 for LoRA training

## Setup

```bash
git clone https://github.com/YOUR_USERNAME/fell-in-love-with-a-lora.git
cd fell-in-love-with-a-lora
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

pip install -r requirements.txt
```

**CUDA (GPU) support:** The `torch` package from PyPI is CPU-only. For GPU acceleration, install the CUDA version separately:

```bash
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

You'll also need **ffmpeg** and **yt-dlp** installed and available on your PATH.

## Quick Start (Phase 1)

```bash
# 1. Download the source video
python scripts/download_source.py

# 2. Extract frames
python scripts/extract_frames.py

# 3. Detect scene cuts and select keyframes
python scripts/select_keyframes.py

# 4. Generate depth maps for keyframes
python scripts/generate_depth_maps.py

# 5. Test the full pipeline on a single frame
python scripts/test_pipeline.py
```

Or use the Colab notebook: `notebooks/test_pipeline.ipynb`

## Project Status

- [x] Phase 1 — Source Processing & Pipeline Validation
- [ ] Phase 2 — LoRA Training
- [ ] Phase 3 — Batch Key Frame Generation
- [ ] Phase 4 — Interpolation & Video Assembly
- [ ] Phase 5 — Polish

## License

MIT
