# AI Anime Movie Generator

Turn a long story into multiple AI-generated animated shots and assemble them into one MP4.

## Features
- Story-to-shot breakdown (blank lines define scene beats).
- Anime visual presets: shonen, cinematic, retro, fantasy.
- Character Bible field to repeat fixed character descriptions across shots.
- CogVideoX video generation through Hugging Face Diffusers.
- FFmpeg assembly into one MP4.

## Requirements
Python 3.10/3.11, NVIDIA CUDA GPU with high VRAM (40GB+ is a safer target for the 5B model), and FFmpeg.

## Run on a GPU machine
```bash
git clone https://github.com/mrynxgod-ops/Animex-.git
cd Animex-
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```
Open the Gradio URL printed in the terminal.

## Configuration
Set VIDEO_MODEL, FPS, FRAMES_PER_SHOT, NUM_INFERENCE_STEPS and GUIDANCE_SCALE in `.env`.

## Limitations
This is a starter pipeline, not a finished professional animation studio. Long films are made by generating many short shots and concatenating them; time and GPU cost scale with story length. Character appearance may drift between shots; the Character Bible helps but does not guarantee identity consistency. CogVideoX is general-purpose, so anime aesthetics are prompt-guided and vary. Check model license and compatibility before changing checkpoints.

GitHub Actions only checks Python syntax. GitHub-hosted runners do not provide the GPU needed for video rendering. Run inference on a GPU machine/cloud VM you control. Never commit API keys or tokens.

Use original or properly licensed characters and references. Project code is MIT; model weights have separate licenses and terms.
