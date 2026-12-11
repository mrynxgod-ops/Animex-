import re

def make_shot_list(story: str, character_bible: str, style_direction: str):
    """Convert story beats into ordered, prompt-ready shots."""
    text = (story or "").strip()
    if not text:
        return []
    blocks = [x.strip() for x in re.split(r"\n\s*\n", text) if x.strip()]
    if len(blocks) == 1:
        sentences = re.split(r"(?<=[.!?])\s+", text)
        blocks, current = [], []
        for sentence in sentences:
            if sentence:
                current.append(sentence)
            if len(" ".join(current)) >= 260:
                blocks.append(" ".join(current))
                current = []
        if current:
            blocks.append(" ".join(current))
    bible = character_bible.strip() or "Use original, visually coherent anime characters."
    return [
        f"{style_direction}. Original anime shot {i}. Character continuity: {bible}. "
        f"Scene action and setting: {beat}. Animate readable movement, coherent camera motion, "
        "consistent costume, expressive acting, polished cinematic composition."
        for i, beat in enumerate(blocks, 1)
    ]
