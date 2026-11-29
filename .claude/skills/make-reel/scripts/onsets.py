"""Check transcript word starts against the sound itself.

Usage: python onsets.py <audio> <transcript.json> [out.json]
A word start that falls in a pause is moved to where the voice actually begins; a start that is
slightly late after a pause is moved back to the onset. Words inside a phrase are left alone.
"""
import json
import subprocess
import sys

import numpy as np

SR, HOP = 16000, 160  # 10 ms frames
audio, src = sys.argv[1], sys.argv[2]
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                     check=True, capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(float) / 32768
n = len(x) // HOP
db = 20 * np.log10(np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-9)
voiced = db > np.percentile(db, 95) - 32

# pauses of at least 120 ms, and the onset that ends each one
onsets, i = [], 0
while i < n:
    if not voiced[i]:
        j = i
        while j < n and not voiced[j]:
            j += 1
        if j < n and (j - i >= 12 or i == 0):
            onsets.append((i * HOP / SR, j * HOP / SR))
        i = j
    else:
        i += 1

data = json.load(open(src, encoding="utf-8"))
words = [w for s in data["segments"] for w in s["words"]]
before = [w["start"] for w in words]
taken = set()
for quiet, onset in onsets:
    # the word spoken after this pause is the first one stamped around it (transcribers often
    # stamp it before the pause has ended, sometimes just before the pause begins)
    for i, w in enumerate(words):
        if i not in taken and quiet - 0.30 <= before[i] <= onset + 0.25:
            w["start"] = round(onset, 2)
            w["end"] = max(w["end"], w["start"] + 0.05)
            taken.add(i)
            break
for old, w in zip(before, words):
    flag = "" if abs(w["start"] - old) < 0.03 else f"  moved {w['start'] - old:+.2f}s"
    print(f"{w['word']:14s} {old:6.2f} -> {w['start']:6.2f}{flag}")
print("pauses:", " ".join(f"{a:.2f}-{b:.2f}" for a, b in onsets))
if len(sys.argv) > 3:
    json.dump(data, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
