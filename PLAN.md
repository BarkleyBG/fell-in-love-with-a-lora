# Project Plan

Recreate 30 seconds of the White Stripes' "Fell In Love With a Girl" Lego stop-motion music video as a side-by-side MP4: the original on the left, an AI-generated realistic version on the right. This is a portfolio piece demonstrating LoRA training, ControlNet conditioning, and video generation pipelines.

The video: https://www.youtube.com/watch?v=fTH71AAxXmM

---

## Phase 1 — Source Processing & Pipeline Validation

**Goal:** Extract frames from the source video, identify keyframes at scene cuts, generate depth maps, and prove the full SDXL + ControlNet pipeline works end-to-end on a single frame.

**Approach:**
- Download the source video with yt-dlp
- Extract all frames as PNGs using ffmpeg
- Detect scene cuts by comparing HSV histograms between consecutive frames — when the histogram difference crosses a threshold, that's a cut
- At each cut boundary, select the first frame, last frame, and midpoint (if the segment is long enough) as keyframes — targeting ~100 total
- Generate depth maps for keyframes using Depth Anything (depth works better than OpenPose for Lego figures, which lack facial landmarks)
- Run SDXL + ControlNet on a single test frame to validate the pipeline

**Key decisions:**
- Depth preprocessor over OpenPose — Lego figures don't have facial landmarks for pose detection
- CSV-driven pipeline — keyframes.csv labels each frame with subject, shot type, and props, allowing automated prompt construction in later phases
- Config-first — all tunable parameters live in `config/pipeline.yaml`, scripts read defaults from there

**Success criteria:** One Lego frame → depth map → SDXL-generated realistic image. The three should be visually comparable — same composition, different style.

**Scripts:**
1. `scripts/download_source.py` — yt-dlp wrapper
2. `scripts/extract_frames.py` — ffmpeg frame extraction + metadata
3. `scripts/select_keyframes.py` — histogram-based scene cut detection
4. `scripts/generate_depth_maps.py` — Depth Anything depth maps
5. `scripts/test_pipeline.py` — single-frame end-to-end validation

---

## Phase 2 — LoRA Training

**Goal:** Train separate LoRA fine-tunes for Jack White and Meg White so the generated frames have recognizable likenesses.

**Approach:**
- Curate ~77 reference photos per band member — varied pose, lighting, angle, consistent era (early 2000s White Stripes era)
- Train on RunPod A100 (~$1.50/hr) using the SDXL LoRA training pipeline from diffusers
- Validate likeness on 3-5 test prompts before committing to batch generation
- Train separate LoRAs rather than one combined model — this allows independent blending at inference time

**Key decisions:**
- Separate LoRAs per member — simpler to train, and we can blend at inference time with weighted merging for frames containing both Jack and Meg
- RunPod over Colab for training — Colab free tier doesn't have enough VRAM or session time for LoRA training
- ~77 images per person — enough for likeness without overfitting

**Open questions:**
- Optimal training hyperparameters (steps, learning rate, rank) given ~77 images
- Whether to use Juggernaut XL or vanilla SDXL base as the foundation
- Best trigger word strategy (e.g., "jckwht person" vs. "Jack White")

**Success criteria:** Generated faces are recognizably Jack and Meg White. Not photorealistic — just clearly identifiable.

---

## Phase 3 — Batch Key Frame Generation

**Goal:** Generate a realistic counterpart for every keyframe (~100 frames), using LoRAs and ControlNet depth conditioning.

**Approach:**
- For each keyframe, read the CSV labels (subject, shot type, props) and auto-construct the prompt
- Route LoRA selection based on the subject column: Jack LoRA for jack frames, Meg LoRA for meg frames, weighted blend for both, none for instrument-only or abstract shots
- Apply ControlNet depth conditioning from the Phase 1 depth maps
- Run SDXL inference with the appropriate LoRA(s) loaded
- Manual QA pass — flag frames that need regeneration, tweak prompts or ControlNet strength

**Key decisions:**
- Prompts auto-constructed from CSV labels — no manual prompt writing per frame
- ControlNet conditioning strength starting at 0.6, tuned per frame type
- Instrument-only frames get loose ControlNet constraint, no LoRA

**Estimated cost:** ~$1-2 GPU time, ~45 minutes on A100

**Success criteria:** Clean, compositionally faithful generated image for every keyframe. Each frame should look like it belongs in the same "realistic music video" — consistent style, lighting, and quality.

---

## Phase 4 — Interpolation & Video Assembly

**Goal:** Fill in the frames between keyframes and assemble the final side-by-side video with audio.

**Approach:**
- Use RIFE to interpolate between keyframes — each pair of consecutive keyframes needs ~6-8 intermediate frames to hit the target frame rate
- Assemble the left (original) and right (generated) sides using ffmpeg's hstack filter
- Extract and sync audio from the original video
- Export as MP4

**Key decisions:**
- RIFE for iteration speed, FILM as a polish option in Phase 5
- Audio synced from original — no generation needed
- Target 24fps output to match source

**Success criteria:** A watchable 30-second side-by-side MP4 with synced audio. Interpolated frames should look smooth — no obvious flickering or morphing artifacts.

---

## Phase 5 — Polish (time permitting)

**Goal:** Quality improvements for portfolio presentation.

**Approach:**
- Replace RIFE interpolation with FILM for smoother results
- Color grade the generated side to match the Lego side's warmth and contrast
- Add a title card and credits
- Write up the process for the portfolio presentation

**Success criteria:** Portfolio-quality output. Not broadcast-quality — but good enough to demonstrate the technical skills involved.
