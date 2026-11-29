"""Render a reel from a plan JSON. Run from the project root.

Usage:
  python render.py <plan.json> bg                         build the graded background video
  python render.py <plan.json> preview <t,t,..> [A] [safe]   still frames and a sheet
  python render.py <plan.json> final                      captions, film look, voice -> plan["out"]

Plan keys: fps, duration, voice, out, bg, fontset, shots[], cards[]
  shot: {src, in, dur, card, cx (0-1), cy (0-1), zoom, speed (<1 = slower), bw, hflip}
  card: {start, end, color (red|white), x, y, w (key word width),
         lines: [{text, style (sans|script|serif), t, times[] (one per word), dx}]}

Captions are flat colour (no shadow, glow or animation) and appear word by word. Grain and
vignette are applied to the footage only. There is deliberately no flicker effect.
"""
import io
import json
import os
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
SAFE = (35, 220, 1045, 1500)
NOTCH = (930, 1000)  # below y=1000 the right-hand buttons start at x=930
COLORS = {"red": (224, 16, 32), "white": (255, 255, 255)}
F = "assets/fonts/"
FONTSETS = {"A": {"sans": (F + "Inter.ttf", 80), "script": (F + "ImperialScript-Regular.ttf", 170),
                  "serif": (F + "DMSerifDisplay-Regular.ttf", 200), "small": (F + "Inter.ttf", 28)}}
TRACKING = {"sans": -1, "small": 4}
# variable-font axis values by axis name
AXES = {"Inter.ttf": {"Weight": 500, "Optical size": 28, "Optical Size": 28}}


def font(style, fontset, size=None):
    path, base = FONTSETS[fontset][style]
    f = ImageFont.truetype(path, size or base)
    want = AXES.get(os.path.basename(path))
    if want:
        vals = []
        for ax in f.get_variation_axes():
            name = ax["name"].decode() if isinstance(ax["name"], bytes) else ax["name"]
            vals.append(want.get(name, ax["default"]))
        f.set_variation_by_axes(vals)
    return f


def text_width(f, text, track):
    if not track:
        return f.getlength(text)
    return sum(f.getlength(c) + track for c in text) - track


def line_image(text, style, fontset, color, size):
    """One line in a flat colour. Returns a dict: img, mask, ink box, baseline."""
    track = TRACKING.get(style, 0)
    if style == "small":
        text = text.upper()
    f = font(style, fontset, size)
    l, t, r, b = f.getbbox(text, anchor="ls")
    r = max(r, int(text_width(f, text, track)))
    pad = 24
    ox, by = pad - l, pad - t
    mask = Image.new("L", (r - l + 2 * pad, b - t + 2 * pad), 0)
    d = ImageDraw.Draw(mask)
    stroke = max(0, round(size / 170)) if style == "script" else 0  # keeps thin script legible
    if track:
        x = ox
        for c in text:
            d.text((x, by), c, font=f, fill=255, anchor="ls")
            x += f.getlength(c) + track
    else:
        d.text((ox, by), text, font=f, fill=255, anchor="ls", stroke_width=stroke, stroke_fill=255)
    ink = mask.getbbox()  # real letter extent, swashes included
    img = Image.new("RGBA", mask.size, COLORS[color] + (0,))  # flat colour, no shadow or glow
    img.putalpha(mask)
    words = text.split()
    cuts = []
    for i in range(1, len(words)):
        head = " ".join(words[:i])
        end = text_width(f, head, track)
        nxt = text_width(f, head + " ", track)
        cuts.append(int(ox + (end + nxt) / 2))
    cuts.append(mask.width)
    return {"img": img, "mask": mask, "ink": ink, "base": by, "cuts": cuts,
            "w": ink[2] - ink[0], "h": ink[3] - ink[1]}


def fit(text, style, fontset, color, width, lo, hi):
    """Size a line to about `width` px, clamped to the size range and the safe zone."""
    probe = line_image(text, style, fontset, color, 150)
    size = int(max(lo, min(hi, 150 * width / probe["w"])))
    line = line_image(text, style, fontset, color, size)
    while line["w"] > SAFE[2] - SAFE[0] - 20 and size > 20:
        size = int(size * 0.95)
        line = line_image(text, style, fontset, color, size)
    return line


KEY_WIDTH = 620
# per style: (target width as a share of the key word, min size, max size)
SUPPORT = {"sans": (0.62, 56, 82), "script": (0.74, 112, 190)}
CLEAR = 6  # min clear px between letters of neighbouring lines


def layout_card(card, fontset):
    """Reference-style lock-up: one big key word, support lines hugging it. With two support lines
    the first sits toward the left and the second toward the right. Lines are packed until letters
    nearly touch, never overlapping."""
    color = card.get("color", "red")
    specs = card["lines"]
    keys = [fit(l["text"], "serif", fontset, color, card.get("w", KEY_WIDTH), 90, 230)
            for l in specs if l["style"] == "serif"]
    key_w = max((k["w"] for k in keys), default=KEY_WIDTH)
    lines, k = [], 0
    for sp in specs:
        st = sp["style"]
        if st == "serif":
            lines.append(keys[k])
            k += 1
        elif st == "small":
            lines.append(line_image(sp["text"], st, fontset, color, 28))
        else:
            share, lo, hi = SUPPORT[st]
            lines.append(fit(sp["text"], st, fontset, color, key_w * share, lo, hi))
    block_w = max(l["w"] for l, sp in zip(lines, specs) if sp["style"] != "small")
    support = [i for i, sp in enumerate(specs) if sp["style"] in SUPPORT]
    xs = []
    for i, (ln, sp) in enumerate(zip(lines, specs)):
        share = 0.5
        if len(support) >= 2 and i in support:
            share = 0.04 if i == support[0] else 0.9
        xs.append(int((block_w - ln["w"]) * share - block_w / 2 + sp.get("dx", 0)))
    canvas = Image.new("L", (W * 2, H), 0)
    tops, prev = [], None
    for i, (ln, sp) in enumerate(zip(lines, specs)):
        crop = ln["mask"].crop(ln["ink"]).point(lambda v: 255 if v > 60 else 0)
        x = W + xs[i]
        rise = ln["base"] - ln["ink"][1]
        if prev is None:
            top = 300
        elif sp["style"] == "small":
            top = prev["top"] + prev["h"] + 28
        else:
            # highest allowed: this baseline stays clearly below the previous one
            top = int(prev["baseline"] + 0.55 * min(rise, ln["h"]) - rise)
            if sp["style"] == "serif" and specs[i - 1]["style"] == "sans":
                top = max(top, int(prev["baseline"]) + 2 * CLEAR)  # key word never nests into plain sans
            wide = Image.new("L", (crop.width + 2 * CLEAR, crop.height + 2 * CLEAR), 0)
            wide.paste(crop, (CLEAR, CLEAR))
            wide = wide.filter(ImageFilter.MaxFilter(2 * CLEAR + 1))
            while top < prev["top"] + prev["h"] + CLEAR:
                box = (x - CLEAR, top - CLEAR, x - CLEAR + wide.width, top - CLEAR + wide.height)
                if ImageChops.darker(canvas.crop(box), wide).getbbox() is None:
                    break
                top += 2
        canvas.paste(255, (x, top), crop)
        tops.append(top)
        prev = {"top": top, "h": ln["h"], "baseline": top + rise}
    first = min(tops)
    height = max(t + l["h"] for t, l in zip(tops, lines)) - first
    y0 = card.get("y", 760) - height / 2
    y0 = max(SAFE[1] + 20, min(y0, SAFE[3] - height - 20))
    left = min(xs)
    right = max(x + l["w"] for x, l in zip(xs, lines))
    shift = card.get("x", W / 2) - (left + right) / 2
    limit = NOTCH[0] if y0 + height > NOTCH[1] else SAFE[2]
    shift = max(SAFE[0] + 20 - left, min(shift, limit - 15 - right))
    return [{"img": l["img"], "cuts": l["cuts"], "times": sp.get("times") or [sp["t"]] * len(l["cuts"]),
             "x": int(x + shift - l["ink"][0]),
             "y": int(y0 + t - first - l["ink"][1])}
            for l, sp, x, t in zip(lines, specs, xs, tops)]


def text_frame(cards, t):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    key = []
    for c in cards:
        if not (c["start"] <= t < c["end"]):
            continue
        for it in c["items"]:
            n = sum(wt <= t + 0.001 for wt in it["times"])
            if not n:
                continue
            img = it["img"]
            if n < len(it["cuts"]):
                img = img.crop((0, 0, it["cuts"][n - 1], img.height))
            canvas.alpha_composite(img, (it["x"], it["y"]))
            key.append((id(it), n))
    return canvas, tuple(key)


def prepare(plan, fontset):
    return [dict(c, items=layout_card(c, fontset)) for c in plan["cards"]]


def run(cmd):
    print(" ".join(str(c) for c in cmd)[:300], flush=True)
    subprocess.run(cmd, check=True)


def build_bg(plan):
    fps = plan["fps"]
    args, chains = ["ffmpeg", "-v", "error", "-y"], []
    for i, s in enumerate(plan["shots"]):
        speed = s.get("speed", 1.0)
        args += ["-ss", str(s["in"]), "-t", str(round(s["dur"] * speed + 0.1, 3)), "-i", s["src"]]
        zoom = s.get("zoom", 1.0)
        f = [f"setpts=(PTS-STARTPTS)/{speed}"]
        if s.get("bw"):  # black-and-white source: warm amber film tone, never plain grey
            f.append("hue=s=0,colorchannelmixer=.44:.80:.20:0:.36:.70:.17:0:.24:.48:.12:0")
        if s.get("hflip"):
            f.append("hflip")
        f.append(f"scale=-2:{int(H * zoom)}:flags=lanczos")
        f.append(f"crop={W}:{H}:x='(iw-{W})*{s.get('cx', 0.5)}':y='(ih-{H})*{s.get('cy', 0.5)}'")
        f += ["setsar=1", f"fps={fps}", f"trim=duration={s['dur']}", "setpts=PTS-STARTPTS", "format=yuv420p"]
        chains.append(f"[{i}:v]{','.join(f)}[v{i}]")
    n = len(plan["shots"])
    grade = ("eq=saturation=0.92:contrast=1.04,"
             "curves=r='0/0.04 0.5/0.52 1/0.99':g='0/0.03 0.5/0.5 1/0.97':b='0/0.05 0.5/0.48 1/0.92'")
    graph = ";".join(chains) + ";" + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,{grade}[out]"
    run(args + ["-filter_complex", graph, "-map", "[out]", "-c:v", "libx264", "-crf", "14",
                "-preset", "medium", "-pix_fmt", "yuv420p", plan["bg"]])


def preview(plan, times, fontset, safe):
    cards = prepare(plan, fontset)
    outdir = os.path.join(os.path.dirname(plan["out"]), "previews")
    os.makedirs(outdir, exist_ok=True)
    overlay = Image.open("assets/safe-zone.png").convert("RGBA") if safe else None
    thumbs = []
    for t in times:
        png = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", plan["bg"], "-frames:v", "1",
                              "-f", "image2pipe", "-vcodec", "png", "-"], check=True, capture_output=True).stdout
        frame = Image.open(io.BytesIO(png)).convert("RGBA")
        frame.alpha_composite(text_frame(cards, t)[0])
        if overlay:
            frame.alpha_composite(overlay)
        frame.convert("RGB").save(os.path.join(outdir, f"{fontset}_{t:05.2f}.png"))
        thumbs.append(frame.convert("RGB").resize((360, 640)))
    sheet = Image.new("RGB", (len(thumbs) * 368, 640), "white")
    for i, im in enumerate(thumbs):
        sheet.paste(im, (i * 368, 0))
    path = os.path.join(outdir, f"sheet_{fontset}.jpg")
    sheet.save(path, quality=88)
    print(path)


def final(plan):
    fps, dur = plan["fps"], plan["duration"]
    cards = prepare(plan, plan.get("fontset", "A"))
    # film look goes on the footage only; captions are laid on top so their colours stay pure
    vf = ("[0:v]noise=alls=3:allf=t+u,vignette=angle=PI/7[b];"
          "[b][1:v]overlay=0:0:format=auto,format=yuv420p[v]")
    af = ("[2:a]highpass=f=70,aecho=0.9:0.9:55|105:0.12|0.06,"
          f"loudnorm=I=-14:TP=-1.5:LRA=11,apad,atrim=0:{dur},afade=t=out:st={dur - 0.6}:d=0.6[a]")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", plan["bg"],
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
           "-i", plan["voice"], "-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]",
           "-t", str(dur), "-c:v", "libx264", "-crf", "19", "-maxrate", "16M", "-bufsize", "32M",
           "-preset", "slow", "-profile:v", "high",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-movflags", "+faststart", plan["out"]]
    print(" ".join(cmd)[:300], flush=True)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last_key, last_bytes = None, None
    for n in range(int(round(dur * fps))):
        frame, key = text_frame(cards, n / fps)
        if key != last_key:
            last_bytes, last_key = frame.tobytes(), key
        p.stdin.write(last_bytes)
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("ffmpeg failed")
    print(plan["out"])


if __name__ == "__main__":
    plan = json.load(open(sys.argv[1], encoding="utf-8"))
    mode = sys.argv[2]
    if mode == "bg":
        build_bg(plan)
    elif mode == "preview":
        fs = sys.argv[4] if len(sys.argv) > 4 else plan.get("fontset", "A")
        preview(plan, [float(x) for x in sys.argv[3].split(",")], fs, len(sys.argv) > 5 and sys.argv[5] == "safe")
    elif mode == "final":
        final(plan)
