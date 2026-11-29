---
name: make-reel
description: Make a finished cinematic quote reel in output/, either typography over a voiceover or a no-voiceover quote reel. Use when the owner adds a voiceover, gives a quote, or asks to make, edit or re-render a reel or video.
---

# Make a reel

Style, safe zone, naming and rights rules are in the root `CLAUDE.md`. Read them first.
Scripts are in `.claude/skills/make-reel/scripts/` (`S/` below). Run everything from the project
root; do not `cd` into subfolders.

First time on a machine: `pip install -r requirements.txt`, install FFmpeg, then
`python S/fetch_fonts.py`.

1. **Pick the voiceover** in `voiceovers/`, choose a slug, create `test/<slug>/clips/`.
2. **Transcribe:** `python S/transcribe.py <voice> test/<slug>/transcript.json en`.
3. **Confirm the text** with the owner. Fix mishearings, keeping the word count.
4. **Sync:** `python S/onsets.py <voice> test/<slug>/transcript.json test/<slug>/transcript_synced.json`.
5. **Clips:** `python S/mixkit.py test/<slug>/clips/mixkit <search,terms> <ids...>` (licence
   checked). Inspect frames and pick in-points with `python S/scan.py`. Record pages in
   `test/<slug>/sources.md`.
6. **Plan:** write `test/<slug>/plan.json`, following `examples/exits/plan.json`. One card per
   short phrase (2–5 words, one `serif` key word, `sans` and `script` support lines). Card words
   match the transcript one for one. Each shot names the `card` it starts on.
7. **Time:** `python S/timing.py plan.json transcript_synced.json`.
8. **Background:** `python S/render.py plan.json bg`.
9. **Place captions:** `python S/subjects.py plan.json sheet.jpg`, then set `x`, `y`, `w` and
   `color` on every card, clear of subjects.
10. **Preview:** `python S/render.py plan.json preview 1.4,3.6,5.4 A safe`.
11. **Render:** `python S/render.py plan.json final`.
12. **Check** one frame per card near its end for overlaps and blending, and `ffprobe` the file.
13. **Deliver** as `output/<slug>.mp4`.
14. **Post caption:** follow `.claude/skills/make-reel/captions.md`, save it to
    `test/<slug>/caption.txt` and show it to the owner. Never repeat the video's text.

**Quote reel (no voiceover):** skip steps 2–4 and 7, and write `start`, `end` and line `t` by
reading time. `render.py final` currently requires a `voice` file, so add a music-only audio
path to it the first time.
