"""Transcribe a voiceover with word timings.

Usage: python transcribe.py <audio> <out.json> [language] [model]
"""
import json
import sys

from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding="utf-8")
audio, out = sys.argv[1], sys.argv[2]
language = sys.argv[3] if len(sys.argv) > 3 else "en"
model_name = sys.argv[4] if len(sys.argv) > 4 else "small"

model = WhisperModel(model_name, device="cpu", compute_type="int8")
segments, info = model.transcribe(audio, language=language, word_timestamps=True)

result = {"audio": audio, "language": language, "duration": info.duration, "segments": []}
for s in segments:
    words = [{"word": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)} for w in s.words]
    result["segments"].append({"text": s.text.strip(), "start": round(s.start, 2), "end": round(s.end, 2), "words": words})

with open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

for s in result["segments"]:
    print(f"{s['start']:6.2f}-{s['end']:6.2f}  {s['text']}")
