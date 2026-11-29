"""Fill word times, card start/end and shot durations in a plan from a transcript.

Usage: python timing.py <plan.json> <transcript.json>

The cards' words, in order, must match the transcript word for word (edit spelling freely, keep
the count). Shots: set "card": <index> on each shot to name the card on which it starts.
"""
import json
import sys

plan_path, transcript_path = sys.argv[1], sys.argv[2]
plan = json.load(open(plan_path, encoding="utf-8"))
transcript = json.load(open(transcript_path, encoding="utf-8"))
spoken = [w["start"] for s in transcript["segments"] for w in s["words"]]
cards = plan["cards"]
total = sum(len(l["text"].split()) for c in cards for l in c["lines"])
if total != len(spoken):
    sys.exit(f"word count differs: plan {total}, transcript {len(spoken)}")

i = 0
for card in cards:
    for line in card["lines"]:
        n = len(line["text"].split())
        line["times"] = [round(max(0.0, t - 0.04), 2) for t in spoken[i:i + n]]
        line["t"] = line["times"][0]
        i += n
for n, card in enumerate(cards):
    card["start"] = 0.0 if n == 0 else card["lines"][0]["times"][0]
for card, following in zip(cards, cards[1:]):
    card["end"] = following["start"]
cards[-1]["end"] = plan["duration"]

shots = plan.get("shots", [])
if shots and all("card" in s for s in shots):
    fps = plan["fps"]
    cuts = [cards[s["card"]]["start"] for s in shots] + [plan["duration"]]
    for shot, a, b in zip(shots, cuts, cuts[1:]):
        shot["dur"] = round((round(b * fps) - round(a * fps)) / fps, 4)
json.dump(plan, open(plan_path, "w", encoding="utf-8"), indent=1)
print("ok:", total, "words,", len(cards), "cards")
