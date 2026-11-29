<div align="center">

# 🎬 Reelsmith

### Drop in a voiceover. Get a cinematic quote reel.

Word-by-word typography, synced to your voice, placed around the subject, inside Instagram's safe zone.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-required-007808?logo=ffmpeg&logoColor=white)
![Built with Claude Code](https://img.shields.io/badge/Built%20with-Claude%20Code-D97757)
![License](https://img.shields.io/badge/License-MIT-yellow)

<img src="docs/demo.gif" width="300" alt="Demo reel">

**[▶ Watch the full demo with sound](docs/demo.mp4)**

*If this helps you make something beautiful, a ⭐ helps others find it.*

</div>

---

## ✨ What it does

- **Understands your voiceover.** Local transcription with word timestamps (faster-whisper), no API key.
- **Syncs to the sound.** Corrects words that are timed before the voice resumes after a pause.
- **Real typography.** A tight three-font lock-up: clean sans, flowing script and a bold serif key word, packed so letters nearly touch and never collide.
- **Word-by-word captions.** Instant, with no bouncy animation.
- **Respects the frame.** A subject map helps you (or Claude) place each caption clear of faces and the sun, inside a Reels safe zone.
- **Cinematic footage.** Licence-checked downloads, a warm grade, fine grain and a soft vignette that never dulls the text.
- **A voice with depth.** A light echo and loudness normalisation.
- **Runs on your computer.** Python and FFmpeg. No watermark.

<div align="center">
<img src="docs/captions.jpg" alt="Every caption from the demo reel" width="900">
</div>

## 🧠 How it works

```mermaid
flowchart LR
    A[🎙️ Voiceover] --> B[Transcribe]
    B --> C[Sync to pauses]
    C --> D[Plan cards and shots]
    E[🌅 Free-licence clips] --> D
    D --> F[Grade and cut]
    F --> G[Place captions]
    G --> H[📱 1080×1920 reel]
```

## 🚀 Quick start

**Requirements:** Python 3.10+, [FFmpeg](https://ffmpeg.org/download.html) on your PATH. Developed on Windows.

```bash
git clone https://github.com/ahmadfarooqofficial/reelsmith.git
cd reelsmith
pip install -r requirements.txt
python .claude/skills/make-reel/scripts/fetch_fonts.py
```

Put your audio in `voiceovers/`.

### Option 1: let Claude Code direct it (recommended)

Open the folder in [Claude Code](https://claude.com/claude-code) and say:

> Make a reel from `voiceovers/1.mp3`.

[`CLAUDE.md`](CLAUDE.md) and the [`make-reel` skill](.claude/skills/make-reel/SKILL.md) teach it the whole workflow and style.

### Option 2: run the steps yourself

```bash
S=.claude/skills/make-reel/scripts
mkdir -p test/myreel/clips

python $S/transcribe.py voiceovers/1.mp3 test/myreel/transcript.json en
python $S/onsets.py voiceovers/1.mp3 test/myreel/transcript.json test/myreel/transcript_synced.json
python $S/mixkit.py test/myreel/clips/mixkit "sunset,clouds" 4119 4695

# write test/myreel/plan.json (copy examples/exits/plan.json and edit paths and words)

python $S/timing.py  test/myreel/plan.json test/myreel/transcript_synced.json
python $S/render.py  test/myreel/plan.json bg
python $S/subjects.py test/myreel/plan.json test/myreel/subjects.jpg
python $S/render.py  test/myreel/plan.json preview 1.0,3.0 A safe
python $S/render.py  test/myreel/plan.json final
```

## 📝 The plan file

One JSON file describes the whole reel. See the [full example](examples/exits/plan.json).

```json
{
  "shots": [{ "src": "test/myreel/clips/mixkit/mk4695.mp4", "in": 1.1, "dur": 2.1, "cx": 0.5, "card": 0 }],
  "cards": [{
    "color": "red", "y": 540, "w": 640,
    "lines": [
      { "text": "Some walked in", "style": "sans" },
      { "text": "and felt like", "style": "script" },
      { "text": "Home.", "style": "serif" }
    ]
  }]
}
```

| Key | Meaning |
|---|---|
| `cx` | Which part of a landscape clip to keep (0 left, 1 right) |
| `card` | The caption on which this shot starts |
| `x`, `y`, `w` | Caption position and key-word width |
| `style` | `sans`, `script` or `serif` (the key word) |

`timing.py` fills in the timings.

## 🎨 Design rules we learned

These came from many rounds of feedback on the first reel:

1. **Copy a good reference closely.** Spacing makes or breaks typography.
2. **Two colours.** Bright red on pale skies, pure white on everything else.
3. **No shadows, glows or boxes.** Choose a better position or clip instead.
4. **Captions only.** No extra labels or watermarks.
5. **No text animation.** Words appear as they are spoken.
6. **Never cover the subject.**
7. **Cut on the caption.** A new thought gets a new shot.
8. **No flicker.** "Old film" effects feel like a glitch on a phone.
9. **Effects go under the text,** so white stays white.
10. **Beautiful beats old.** HD nature outperformed soft archive footage for this style.
11. **Hooks vary.** Never open every reel the same way.

## ✍️ Post captions

A [caption template](.claude/skills/make-reel/captions.md) helps write post text that adds to the reel instead of repeating it.

## 🗺️ Roadmap

- [ ] Automatic `plan.json` from a transcript
- [ ] Music-only quote reels
- [ ] Urdu and Hindi captions
- [ ] More typography sets
- [ ] Tested on macOS and Linux

Want to help? See [CONTRIBUTING.md](CONTRIBUTING.md).

## 🎵 Music

Reelsmith exports your voice without a song. Add one from Instagram's music library when you post, or mix in a track you are licensed to use. Please don't rip copyrighted music.

## ⚠️ Good to know

- The workflow is built around **English** captions. Urdu and Hindi need extra fonts and text-shaping work.
- Reels **without** a voiceover need a small change to `render.py`.
- The safe zone is a practical guide, not an official Instagram specification. Check your preview.
- `mixkit.py` depends on Mixkit's website layout and may need updates. Always check each clip's licence.

## 🙌 Credits

**Created and art-directed by [Ahmad Farooq](https://github.com/ahmadfarooqofficial).** The voice, the references and every style rule here come from his direction, refined feedback by feedback. Built with [Claude Code](https://claude.com/claude-code).

Demo footage from [Mixkit](https://mixkit.co/) ([sources](examples/exits/sources.md)). Fonts: Inter, Imperial Script and DM Serif Display (SIL Open Font License). Transcription: [faster-whisper](https://github.com/SYSTRAN/faster-whisper).

## 📄 License

[MIT](LICENSE) for the code and docs. Footage and fonts keep their own licences.
