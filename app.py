import os
from pathlib import Path
import gradio as gr
from dotenv import load_dotenv
from pipeline.story import make_shot_list
from pipeline.video import render_movie

load_dotenv()
OUT = Path(os.getenv("OUTPUT_DIR", "outputs"))
OUT.mkdir(parents=True, exist_ok=True)

STYLES = {
    "Shonen anime": "Original Japanese shonen anime look, expressive line art, bold cel shading, dynamic action composition, dramatic perspective, vivid controlled colors, hand-painted backgrounds",
    "Cinematic anime": "Cinematic 2D Japanese animation, atmospheric lighting, expressive acting, detailed painted backgrounds, film-like composition",
    "Retro anime": "Traditional 1990s hand-drawn cel animation look, painted backgrounds, subtle film grain, strong silhouettes",
    "Fantasy anime": "Original fantasy anime film aesthetic, magical particles, ornate environments, painterly lighting, detailed 2D animation",
}

def preview(story, bible, style):
    shots = make_shot_list(story, bible, STYLES[style])
    return "\n\n".join(f"SHOT {i+1}\n{s}" for i, s in enumerate(shots))

def generate(story, bible, style, negative, progress=gr.Progress()):
    if not story or not story.strip():
        raise gr.Error("Enter a story or scene description first.")
    shots = make_shot_list(story, bible, STYLES[style])
    if not shots:
        raise gr.Error("No scenes found.")
    result = render_movie(shots, negative, OUT, progress)
    return str(result), f"Completed {len(shots)} shots and assembled the MP4."

with gr.Blocks(title="AI Anime Movie Generator", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🎬 AI Anime Movie Generator\nEnter a complete story. Separate major scene beats with blank lines.")
    with gr.Row():
        with gr.Column():
            story = gr.Textbox(label="Complete story / scene prompt", lines=12)
            bible = gr.Textbox(label="Character Bible", lines=5, placeholder="Kai: young original ninja, messy black hair, navy jacket, red scarf...")
            style = gr.Dropdown(list(STYLES), value="Shonen anime", label="Visual direction")
            negative = gr.Textbox(label="Negative prompt", value="watermark, text, logo, blurry, distorted anatomy, extra limbs, flicker")
            p = gr.Button("Preview shot breakdown")
            go = gr.Button("Generate complete movie", variant="primary")
        with gr.Column():
            plan = gr.Textbox(label="Shot plan", lines=18)
            video = gr.Video(label="Final MP4")
            status = gr.Markdown()
    p.click(preview, [story, bible, style], plan)
    go.click(generate, [story, bible, style, negative], [video, status])

if __name__ == "__main__":
    demo.queue(max_size=2).launch(server_name="0.0.0.0", server_port=7860)
