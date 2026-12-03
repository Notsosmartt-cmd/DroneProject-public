"""Contact sheet of raw renders with their label boxes. Usage: python preview.py OUT.png name [name ...]"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
DATA = Path(__file__).resolve().parent / "dataset"
meta = {m["file"]: m for m in json.loads((DATA / "meta.json").read_text())["images"]}
names = sys.argv[2:] or list(meta)[:6]
cols = 2
sheet = Image.new("RGB", (cols * 800, ((len(names) + 1) // cols) * 450))
for n, name in enumerate(names):
    im = Image.open(DATA / "raw" / f"{name}.png").convert("RGB")
    d = ImageDraw.Draw(im)
    for p in meta[name]["people"]:
        colour = (255, 220, 0) if p["target"] else (255, 60, 60)
        d.rectangle(p["box"], outline=colour, width=3)
        d.text((p["box"][0] + 3, p["box"][1] - 14), f'{p["person"]} {p["visible"]}', fill=colour)
    sheet.paste(im.resize((800, 450)), ((n % cols) * 800, (n // cols) * 450))
sheet.save(sys.argv[1])
