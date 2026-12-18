# OmniVoice Studio — Bangla/English voiceover for video

One-command setup: `bash voiceover/setup.sh`

Local zero-shot TTS (k2-fsa/OmniVoice, Apache-2.0). Bangla = 271.76h training data.
Weights live in `.hf/` (3.1 GB, already downloaded). No API key, no per-render cost.

## Layout
```
.venv/            python 3.12 env (omnivoice + torch + soundfile)
.hf/              model weights cache
refs/             your reference voice clips (3-10s) for cloning
scripts/gen.py    single render
scripts/batch.py  batch render (loads model once)
scripts/queue/    drop .txt scripts here for batch
output/           rendered .wav / .mp3
```

## Single render

```bash
cd voiceover

# Auto voice (model picks)
.venv/bin/python scripts/gen.py --file scripts/queue/test-bangla.txt \
  --out output/vo.wav

# Voice design (described voice) - EN/ZH trained, less stable in Bangla
.venv/bin/python scripts/gen.py --text "..." \
  --instruct "female, low pitch" --out output/vo.wav

# Voice cloning (your own voice) - the stable, recommended mode
.venv/bin/python scripts/gen.py --file script.txt \
  --ref-audio refs/fahim.wav \
  --ref-text "reference clip-এ আপনি যা বলেছেন হুবহু সেটা" \
  --out output/vo.wav
```

Useful flags: `--steps 16` (fast) / `32` (quality) · `--speed 1.05` ·
`--pause 0.28` (gap between sentences) · `--device cuda:0`

## Your own voice (the main event)

Record 3-10s of clean Bangla, then build a reusable profile once:

```bash
ffmpeg -i recording.m4a -ac 1 -ar 24000 refs/fahim.wav
./.venv/bin/python scripts/make_voice.py --ref-audio refs/fahim.wav \
  --ref-text "clip-এ আপনি হুবহু যা বলেছেন" --name fahim
```

From then on every render just names the profile:

```bash
./.venv/bin/python scripts/gen.py --file script.txt --voice fahim --steps 32 \
  --out output/vo.wav
```

Full recording rules: [refs/RECORDING-GUIDE.md](refs/RECORDING-GUIDE.md)

## Batch

```bash
# put N .txt files in scripts/queue/, then:
.venv/bin/python scripts/batch.py --ref-audio refs/fahim.wav \
  --ref-text "..." --steps 24
```

## WAV -> MP3 for the editor

```bash
ffmpeg -y -i output/vo.wav -codec:a libmp3lame -b:a 192k output/vo.mp3
```

## Measured speed (this box: 4 vCPU, no GPU)

| steps | RTF | 60s voiceover takes |
|---|---|---|
| 16 | ~3.0 | ~3 min |
| 32 | ~6.3 | ~6 min |

On an NVIDIA GPU the project README claims RTF 0.025 — ~250x faster than here.

## Voice cloning — how to get a good reference

1. Record 3-10s of clean speech, **in Bangla** (cross-lingual refs carry an accent).
2. No music, no room echo, consistent mic distance.
3. Save as `refs/<name>.wav`, write the exact transcript into `--ref-text`.
4. Reuse it across sessions:
   ```python
   p = model.create_voice_clone_prompt(ref_audio="refs/fahim.wav", ref_text="...")
   p.save("refs/fahim.pt")
   ```

## Gotchas

- Numbers: write them in words ("২০২৫" -> "দুই হাজার পঁচিশ") or pass `normalize_text=True`.
- Banglish: write English words in Bangla script ("ব্র্যান্ড", not "brand").
- Non-verbal tags work inline: `[laughter]`, `[sigh]`, `[surprise-ah]`.
- `HF_HUB_DISABLE_XET=1` is required here; the Xet transfer hosts are blocked.
