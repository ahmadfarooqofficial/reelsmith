"""Labelled frame sheet for picking exact in-points.

Usage: python scan.py <out.jpg> <src>@<t0>:<t1>:<step> [<src>@...]
One row per range; each frame is labelled with its time in seconds.
"""
import io
import subprocess
import sys

from PIL import Image, ImageDraw

TW = 200
rows = []
for spec in sys.argv[2:]:
    src, rng = spec.rsplit("@", 1)
    t0, t1, step = (float(x) for x in rng.split(":"))
    row, t = [], t0
    while t <= t1 + 1e-6:
        png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1",
                              "-vf", f"scale={TW}:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
                             capture_output=True).stdout
        im = Image.open(io.BytesIO(png)).convert("RGB") if png else Image.new("RGB", (TW, 150), "gray")
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 58, 16], fill="black")
        d.text((3, 2), f"{t:.1f}", fill="yellow")
        row.append(im)
        t += step
    rows.append(row)
cols = max(len(r) for r in rows)
h = max(im.height for r in rows for im in r)
sheet = Image.new("RGB", (cols * (TW + 4), len(rows) * (h + 4)), "white")
for y, r in enumerate(rows):
    for x, im in enumerate(r):
        sheet.paste(im, (x * (TW + 4), y * (h + 4)))
sheet.save(sys.argv[1], quality=85)
print(sys.argv[1])
