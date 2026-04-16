"""End-to-end pipeline test: one frame → depth map → SDXL + ControlNet → output.

Validates the full generation pipeline works before batch processing.
Saves a 3-panel comparison image: original | depth map | generated.
"""

import argparse
import csv
import sys
import time
from pathlib import Path

import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.config import load_config
from src.utils.paths import ensure_dir, resolve_path


def pick_default_frame(config: dict) -> str:
    """Pick the first frame from keyframes.csv, or fall back to 00001."""
    csv_path = resolve_path(config["depth"]["input_csv"])
    if csv_path.exists():
        with open(csv_path) as f:
            reader = csv.DictReader(f)
            first = next(reader, None)
            if first:
                return first["frame_id"]
    return "00001"


def generate_depth(frame_path: Path, model_name: str, device: str) -> Image.Image:
    """Generate a depth map for a single frame."""
    from transformers import pipeline as tf_pipeline

    depth_pipe = tf_pipeline("depth-estimation", model=model_name, device=device)
    image = Image.open(frame_path)
    result = depth_pipe(image)
    depth_map = result["depth"]
    if depth_map.size != image.size:
        depth_map = depth_map.resize(image.size, Image.BILINEAR)
    return depth_map


def generate_image(
    depth_map: Image.Image,
    prompt: str,
    negative_prompt: str,
    config: dict,
) -> Image.Image:
    """Run SDXL + ControlNet depth-conditioned generation."""
    from diffusers import ControlNetModel, StableDiffusionXLControlNetPipeline

    gc = config["generation"]

    print("Loading ControlNet model...")
    controlnet = ControlNetModel.from_pretrained(
        gc["controlnet_model"],
        torch_dtype=torch.float16,
    )

    print("Loading SDXL pipeline...")
    pipe = StableDiffusionXLControlNetPipeline.from_pretrained(
        gc["sdxl_model"],
        controlnet=controlnet,
        torch_dtype=torch.float16,
    )

    # Use CPU offload for Colab T4 compatibility
    pipe.enable_model_cpu_offload()

    # Optional: xformers for memory efficiency
    try:
        pipe.enable_xformers_memory_efficient_attention()
        print("Using xformers memory-efficient attention")
    except Exception:
        pass

    generator = torch.Generator(device="cpu").manual_seed(gc["seed"])

    print(f"Generating (steps={gc['num_inference_steps']}, scale={gc['controlnet_conditioning_scale']})...")
    result = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        image=depth_map,
        controlnet_conditioning_scale=gc["controlnet_conditioning_scale"],
        num_inference_steps=gc["num_inference_steps"],
        guidance_scale=gc["guidance_scale"],
        generator=generator,
    ).images[0]

    return result


def make_comparison(original: Image.Image, depth: Image.Image, generated: Image.Image) -> Image.Image:
    """Create a 3-panel side-by-side comparison image."""
    # Resize all to same height
    h = max(original.height, depth.height, generated.height)
    panels = []
    for img in [original, depth, generated]:
        if img.mode != "RGB":
            img = img.convert("RGB")
        w = int(img.width * h / img.height)
        panels.append(img.resize((w, h), Image.LANCZOS))

    total_w = sum(p.width for p in panels)
    comparison = Image.new("RGB", (total_w, h))
    x = 0
    for p in panels:
        comparison.paste(p, (x, 0))
        x += p.width
    return comparison


def main():
    config = load_config()
    gc = config["generation"]
    dc = config["depth"]

    parser = argparse.ArgumentParser(description="End-to-end pipeline test")
    parser.add_argument("--frame-id", default=None, help="Frame ID to test (e.g. 00042)")
    parser.add_argument("--prompt", default=None, help="Override generation prompt")
    parser.add_argument("--steps", type=int, default=None, help="Override inference steps")
    parser.add_argument("--controlnet-scale", type=float, default=None,
                        help="Override ControlNet conditioning scale")
    args = parser.parse_args()

    frame_id = args.frame_id or pick_default_frame(config)
    if args.steps:
        gc["num_inference_steps"] = args.steps
    if args.controlnet_scale:
        gc["controlnet_conditioning_scale"] = args.controlnet_scale

    frame_path = resolve_path(config["frames"]["output_dir"]) / f"frame_{frame_id}.png"
    if not frame_path.exists():
        print(f"Frame not found: {frame_path}")
        sys.exit(1)

    output_dir = resolve_path(config["output"]["dir"])
    ensure_dir(output_dir)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device: {device}")
    if device == "cuda":
        print(f"GPU: {torch.cuda.get_device_name()}")
        print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")

    # Step 1: Depth map
    print(f"\n--- Step 1: Depth map for frame_{frame_id} ---")
    t0 = time.time()
    depth_map = generate_depth(frame_path, dc["model"], device)
    print(f"Depth map: {time.time() - t0:.1f}s")

    # Step 2: SDXL generation
    prompt = args.prompt or gc["prompt_template"].format(
        subject="person playing guitar",
        shot_type="medium shot",
    )
    print(f"\n--- Step 2: SDXL + ControlNet ---")
    print(f"Prompt: {prompt}")
    t1 = time.time()
    generated = generate_image(depth_map, prompt, gc["negative_prompt"], config)
    print(f"Generation: {time.time() - t1:.1f}s")

    # Step 3: Save comparison
    print(f"\n--- Step 3: Saving comparison ---")
    original = Image.open(frame_path)
    comparison = make_comparison(original, depth_map, generated)
    output_path = output_dir / "test_pipeline_result.png"
    comparison.save(output_path)
    print(f"Saved: {output_path}")

    # Also save individual images
    depth_map.save(output_dir / f"test_depth_{frame_id}.png")
    generated.save(output_dir / f"test_generated_{frame_id}.png")

    total = time.time() - t0
    print(f"\nTotal time: {total:.1f}s")
    if device == "cuda":
        print(f"Peak VRAM: {torch.cuda.max_memory_allocated() / 1e9:.2f} GB")


if __name__ == "__main__":
    main()
