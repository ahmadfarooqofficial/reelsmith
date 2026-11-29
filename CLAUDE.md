# Reelsmith: voiceover quote reels

This folder produces short Instagram reels: deep, reality-based quotes, told by the owner's
voiceover, over beautiful cinematic footage with minimal typography.

The owner records or generates the voiceovers (for example with ElevenLabs). Claude turns each
one into a finished video. Ask if the video type is unclear. The approved look was art-directed
by the owner, Ahmad Farooq; `examples/exits/` is the reference build.

## Folders

| Folder | Purpose |
|---|---|
| `voiceovers/` | Input. The owner drops audio files here. Never edit or delete them. |
| `test/` | Workshop. Transcripts, clips, previews and drafts, one subfolder per reel. |
| `output/` | Final reels only. Keep it clean: finished MP4 files and nothing else. |
| `assets/` | Fonts, music and the safe-zone overlay. |
| `ref/` | The owner's private style and music references. Never published. |
| `examples/` | Plan, transcript and clip sources of a finished reel. |
| `docs/` | Images and demo for the README. |
| `.claude/skills/` | Project skills, each in `<name>/SKILL.md`. |

## Naming

One short slug per reel, used everywhere:
`voiceovers/<file>.mp3` → `test/<slug>/` → `output/<slug>.mp4`

## How to make a reel

Follow the `make-reel` skill in `.claude/skills/make-reel/SKILL.md`.

## Goal

Reach as many viewers as possible. Views cannot be promised, so design for them:

- Hook in the first 1–2 seconds: strong opening words over a striking frame.
- Hooks are short, instant and relatable. Each script opens in a different way (question,
  statement, command, confession, scene, number); never the same pattern across a batch.
- Quotes that feel personal and true, worth saving or sending to someone.
- Short enough to watch twice; where possible the end loops into the start.
- After posting, ask the owner for watch time, shares and saves, and adjust.

## Reel types

| Type | Voiceover | Text | Length |
|---|---|---|---|
| **Typography** | Yes | "Red mix" lock-ups timed to the voice | 15–35 s |
| **Quote** | No | One quote or short poem, placed where it suits the frame | 7–30 s |

- Quote reels: beautiful art or clip background, quote clear of the subject, held long enough to
  read twice. Approve the text first.

## Style

- **Format:** 1080×1920 (9:16), 30 fps, H.264 MP4 with AAC audio.
- **Mood:** modern and minimal. Slow, cinematic, deep.
- **Footage:** beautiful HD nature (sunsets, sea, mountains, clouds, silhouettes) and art-like
  motion that matches each line. Not old black-and-white or sepia archive film. Prefer sources
  of 1080p or higher.
- **Film look:** light warm grade, fine grain and soft vignette on the footage only, never over
  the captions. **No flicker effect.**
- **Voice:** a very light echo, so it feels immersive.

## Typography: "red mix"

Each phrase is one tight stacked lock-up mixing three voices, like the owner's reference
("Give me / *a short* / **Break**"):

| Role | Look | Font |
|---|---|---|
| Small connecting words | Clean sans | Inter |
| Soft phrase | Elegant script with swashes | Imperial Script |
| The key word | Heavy high-contrast serif, largest | DM Serif Display |

- Support lines hug the key word: first one towards the left, second towards the right, nearly
  touching, never overlapping. One phrase on screen at a time, 2–5 words.
- Two colours only: bright red (`#E01020`) on pale backgrounds, pure white on dark, orange,
  pink or other mid-tone backgrounds. Text must never blend into the background.
- Flat colour only: **no shadow, glow, outline or box**. Get contrast from colour choice, text
  position and the clip.
- **Captions only.** No author line, source line, watermark or other extra text.
- Captions appear **word by word, instantly**, as spoken. No fade, slide or other animation.
- Cut to the next shot when its caption starts.

## Safe zone (1080×1920)

The owner's chosen zone:

| Edge | Keep clear |
|---|---|
| Top | 0–220 px |
| Bottom | below y=1500 (420 px) |
| Sides | 35 px |
| Right-side buttons | below y=1000, nothing right of x=930 |

- Choose each caption's position for that shot: empty space, never covering a person, face, sun,
  boat or other main subject.
- Overlay for preview frames only: `assets/safe-zone.png`. Never put it in a final render.
- Check the first reel in Instagram's own preview.

## Lessons learned

- Transcribers mishear words (for example "worlds are stage" for "world's a stage"). Show the
  transcript to the owner, fix spelling, keep the word count.
- Transcribers often time a word before the voice resumes after a pause. Run `onsets.py`.
- Look at frames before using any clip, and check one frame per caption after rendering.
- When the owner supplies a reference, copy its spacing and behaviour closely.
- Change only what was asked once the owner approves a version, and keep a backup of it.

## Music and footage rights

- Footage: public domain or free-licence sources (Mixkit has been the best source). Check each
  clip's licence and log its page in `test/<slug>/sources.md`. No random YouTube clips.
- Do not rip or mix in copyrighted songs, even short parts. Export the reel without the song and
  let the owner add it from Instagram's music library (say which part to choose), or use a
  licensed track from `assets/music/`, quietly under the voice (about -24 LUFS; voice -14).
- Owner's taste: emotional, nostalgic, cinematic, such as Indila "Love Story", The Stranglers
  "Golden Brown", "The World We Knew" (instrumental) and "Anlatamam" (piano cover).

## Languages and quotes

Mostly English. Some reels will use Hindi, Urdu or Roman Urdu/Hindi, and classics such as
Shakespeare.

| Text | Font |
|---|---|
| English and Roman Urdu/Hindi | The "red mix" fonts |
| Urdu script | Noto Nastaliq Urdu (right to left, extra line height) |
| Hindi (Devanagari) | Tiro Devanagari Hindi |

- Ask which script to show (native or Roman). Set the transcription language explicitly and
  have the owner check the text.
- Urdu and Hindi need correct letter joining (PIL `raqm` support); the word-by-word reveal is
  left to right and needs adapting for Urdu.
- Check the exact wording and author of any attributed quote against a reliable source.

## Git and GitHub

- Repository: `ahmadfarooqofficial/reelsmith` (public). `.gitignore` ignores everything except
  listed files. Add an exception for each new file that should be public.
- Commit and push only when the owner asks. Review the staged file list first.
- The owner is the author. Add Claude as co-author with a `Co-Authored-By:` line at the end of
  every commit message Claude writes.

## Tools and rules

- FFmpeg / FFprobe, Python 3.10+ (`requirements.txt`). Fonts: `scripts/fetch_fonts.py`.
- Developed on Windows PowerShell 5.1 (no `&&`).
- Run commands from the project root and work only inside this folder.
- Show the owner the transcript for approval before rendering.
- Keep replies short and simple.
