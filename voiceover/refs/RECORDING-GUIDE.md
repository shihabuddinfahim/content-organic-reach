# Your voice, cloned — recording guide

The clone is only as good as the 3-10 seconds you feed it. Spend five minutes here
and you get a voice-over artist that never gets tired, never raises its rate, and
sounds like you in every video you ever make.

## 1. Record

| Rule | Why |
|---|---|
| **3-10 seconds**, no more | longer slows inference and *degrades* cloning quality |
| **Bangla**, not English | a cross-lingual reference carries that language's accent over |
| **Phone voice memo is fine** | a USB mic is better, but not required |
| **Quiet room, no echo** | bathrooms and empty rooms ruin it; a room with curtains, bed, sofa is ideal |
| **No music, no background** | the model clones whatever it hears, noise included |
| **One steady distance** | a hand's width from your mouth, held still |
| **Normal narration voice** | record how you want to *sound in videos*, not how you chat |

## 2. What to say

Any natural Bangla sentence. A line with varied sounds works best:

> আসসালামু আলাইকুম, আমি ফাহিম। আজকে আমরা একটা নতুন বিষয় নিয়ে কথা বলবো।

Write down **exactly** what you said — word for word. That transcript matters.

## 3. Convert to WAV

```bash
ffmpeg -i recording.m4a -ac 1 -ar 24000 refs/fahim.wav
```

## 4. Build the profile (once)

```bash
./.venv/bin/python scripts/make_voice.py \
  --ref-audio refs/fahim.wav \
  --ref-text "আসসালামু আলাইকুম, আমি ফাহিম। আজকে আমরা একটা নতুন বিষয় নিয়ে কথা বলবো।" \
  --name fahim
```

This writes `refs/fahim.pt`. It audits the clip first and warns about length,
channels and sample rate before spending time on encoding.

## 5. Use it forever

```bash
# single video
./.venv/bin/python scripts/gen.py --file scripts/queue/video-01.txt \
  --voice fahim --steps 32 --out output/video-01.wav

# a whole night's queue
./.venv/bin/python scripts/batch.py --voice fahim --steps 32
```

No reference audio reloading, no Whisper pass, identical voice every single render.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Sounds robotic / muffled | reference clip has noise or echo — re-record |
| Wrong accent on English words | write them in Bangla script instead |
| Voice drifts between sentences | use a profile (`--voice`), not `--ref-audio` |
| Too flat for storytelling | `--speed 0.92 --pause 0.6` |

## One thing to be clear about

Clone **your own** voice, or a voice whose owner has agreed in writing. Cloning
someone else's voice without that is both a legal problem and a brand problem.
