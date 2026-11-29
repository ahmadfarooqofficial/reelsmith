"""Sheet of background frames per caption card, with a coordinate grid, for placing text.

Usage: python subjects.py <plan.json> <out.jpg>
One column per card; top row = card start, bottom row = card end.
"""
import io
import json
import subprocess
import sys

from PIL import Image, ImageDraw

plan = json.load(open(sys.argv[1], encoding="utf-8"))
cols = []
for n, c in enumerate(plan["cards"]):
    col = Image.new("RGB", (360, 1286), "white")
    for row, t in enumerate((c["start"] + 0.05, c["end"] - 0.12)):
        png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", plan["bg"], "-frames:v", "1",
                              "-f", "image2pipe", "-vcodec", "png", "-"], check=True, capture_output=True).stdout
        im = Image.open(io.BytesIO(png)).convert("RGB").resize((360, 640))
        d = ImageDraw.Draw(im)
        for y in range(240, 1920, 240):
            d.line([(0, y // 3), (360, y // 3)], fill=(0, 255, 120))
            d.text((2, y // 3 - 12), str(y), fill=(0, 255, 120))
        d.line([(180, 0), (180, 640)], fill=(0, 255, 120))
        d.text((100, 4), f"card {n}  {t:.1f}s", fill=(255, 255, 0))
        col.paste(im, (0, row * 646))
    cols.append(col)
sheet = Image.new("RGB", (len(cols) * 368, 1286), "white")
for i, col in enumerate(cols):
    sheet.paste(col, (i * 368, 0))
sheet.save(sys.argv[2], quality=85)
print(sys.argv[2])
