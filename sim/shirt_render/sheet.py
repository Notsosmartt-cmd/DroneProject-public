"""Put the test renders on one sheet, with the automatic shirt label drawn on each."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "out"
labels = json.loads((OUT / "labels.json").read_text())
titles = {"close_back": "Back, close", "close_front": "Front, close", "back_6m_sun": "Back, 6 m, sun",
          "back_6m_backlit": "Back, 6 m, backlit", "front_6m_overcast": "Front, 6 m, overcast",
          "back_10m_sun": "Back, 10 m, sun"}
font = ImageFont.truetype("arial.ttf", 30)
sheet = Image.new("RGB", (1920, 3 * 540), "black")
for n, (name, title) in enumerate(titles.items()):
    im = Image.open(OUT / f"{name}.png").convert("RGB")
    ImageDraw.Draw(im).rectangle(labels[name]["shirt_box_xyxy"], outline=(255, 230, 0), width=3)
    tile = im.crop((480, 135, 1440, 1080 - 135 + 0)).resize((960, 810)).crop((0, 135, 960, 675))
    d = ImageDraw.Draw(tile)
    d.rectangle((0, 0, 380, 44), fill="black")
    d.text((10, 5), title, font=font, fill="white")
    sheet.paste(tile, ((n % 2) * 960, (n // 2) * 540))
sheet.save(OUT / "test_sheet.png")
