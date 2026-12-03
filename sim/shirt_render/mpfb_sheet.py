"""Put the MPFB renders on one sheet."""
from pathlib import Path
from PIL import Image
OUT = Path(__file__).resolve().parent / "out"
ims = [Image.open(OUT / f"mpfb_{n}.png").convert("RGB") for n in ("front", "back", "side", "close", "drone_6m")]
sheet = Image.new("RGB", (900 * len(ims), 1100))
for k, im in enumerate(ims):
    sheet.paste(im, (k * 900, 0))
sheet.resize((1800, 440), Image.LANCZOS).save(OUT / "mpfb_sheet_small.png")
sheet.crop((0, 0, 3600, 1100)).resize((1800, 550), Image.LANCZOS).save(OUT / "mpfb_sheet.png")
