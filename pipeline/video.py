import os
import gc
import subprocess
from pathlib import Path
import torch
import imageio
from diffusers import CogVideoXPipeline

_PIPE = None

def get_pipe():
    global _PIPE
    if _PIPE is None:
        model = os.getenv("VIDEO_MODEL", "THUDM/CogVideoX-5b")
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        _PIPE = CogVideoXPipeline.from_pretrained(model, torch_dtype=dtype)
        try:
            _PIPE.enable_model_cpu_offload()
        except Exception:
            _PIPE.to("cuda")
        try:
            _PIPE.vae.enable_slicing()
            _PIPE.vae.enable_tiling()
        except Exception:
            pass
    return _PIPE

def save_frames(frames, path, fps):
    writer = imageio.get_writer(str(path), fps=fps, codec="libx264", quality=8)
    try:
        for frame in frames:
            writer.append_data(frame)
    finally:
        writer.close()

def render_movie(shots, negative_prompt, output_dir: Path, progress=None):
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU not detected. Run on an NVIDIA GPU machine with CUDA-enabled PyTorch.")
    output_dir.mkdir(parents=True, exist_ok=True)
    fps = int(os.getenv("FPS", "8"))
    nframes = int(os.getenv("FRAMES_PER_SHOT", "49"))
    steps = int(os.getenv("NUM_INFERENCE_STEPS", "30"))
    guidance = float(os.getenv("GUIDANCE_SCALE", "6.0"))
    pipe = get_pipe()
    normalized = []
    for i, prompt in enumerate(shots):
        if progress:
            progress((i + 0.05) / len(shots), desc=f"Rendering shot {i+1}/{len(shots)}")
        with torch.inference_mode():
            output = pipe(prompt=prompt, negative_prompt=negative_prompt or None,
                          num_frames=nframes, num_inference_steps=steps,
                          guidance_scale=guidance)
        raw = output_dir / f"shot_{i+1:03d}.mp4"
        save_frames(output.frames[0], raw, fps)
        norm = output_dir / f"norm_{i+1:03d}.mp4"
        subprocess.run(["ffmpeg", "-y", "-i", str(raw), "-vf",
                        f"fps={fps},scale=720:480:force_original_aspect_ratio=decrease,pad=720:480:(ow-iw)/2:(oh-ih)/2",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(norm)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        normalized.append(norm)
        del output
        gc.collect()
        torch.cuda.empty_cache()
    concat = output_dir / "concat.txt"
    concat.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in normalized), encoding="utf-8")
    final = output_dir / "anime_movie.mp4"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(final)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if progress:
        progress(1.0, desc="Movie assembled")
    return final
