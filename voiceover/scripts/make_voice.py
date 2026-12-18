#!/usr/bin/env python
"""
Turn one reference recording into a reusable voice profile (.pt).

Encode once, then every later render loads the profile instead of
re-reading and re-transcribing the audio — faster, and identical every time.

  python scripts/make_voice.py --ref-audio refs/fahim.wav \
      --ref-text "clip-এ আপনি হুবহু যা বলেছেন" --name fahim
"""
import argparse, os, sys, wave, contextlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("HF_HOME", str(ROOT / ".hf"))

import torch
from omnivoice import OmniVoice

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen import pick_device


def audit_clip(path: Path) -> list[str]:
    """Cheap quality gate on the reference clip. Returns warnings."""
    warn: list[str] = []
    try:
        with contextlib.closing(wave.open(str(path), "rb")) as w:
            frames, rate = w.getnframes(), w.getframerate()
            secs = frames / float(rate)
            ch = w.getnchannels()
    except wave.Error:
        return ["not a plain WAV — convert with: "
                f"ffmpeg -i {path} -ac 1 -ar 24000 {path.with_suffix('.clean.wav')}"]

    if secs < 3:
        warn.append(f"only {secs:.1f}s — use 3-10s, shorter clips clone poorly")
    if secs > 10:
        warn.append(f"{secs:.1f}s — longer than 10s slows inference and can "
                    "degrade cloning; trim it")
    if ch != 1:
        warn.append(f"{ch} channels — mono is better: "
                    f"ffmpeg -i {path} -ac 1 -ar 24000 mono.wav")
    if rate < 16000:
        warn.append(f"{rate} Hz — re-record at 24 kHz or higher")
    return warn


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref-audio", required=True)
    ap.add_argument("--ref-text", help="exact transcript; omitted -> Whisper")
    ap.add_argument("--name", required=True, help="profile name, e.g. fahim")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--model", default="k2-fsa/OmniVoice")
    args = ap.parse_args()

    ref = Path(args.ref_audio)
    if not ref.exists():
        print(f"Not found: {ref}", file=sys.stderr)
        return 1

    for w in audit_clip(ref):
        print(f"  warning: {w}")

    device, dtype = pick_device(args.device)
    print(f"device={device}  encoding reference...")
    model = OmniVoice.from_pretrained(args.model, device_map=device, dtype=dtype)

    kw = {"ref_audio": str(ref)}
    if args.ref_text:
        kw["ref_text"] = args.ref_text
    prompt = model.create_voice_clone_prompt(**kw)

    out = ROOT / "refs" / f"{args.name}.pt"
    prompt.save(out)
    print(f"\nSaved voice profile: {out}")
    print(f"Use it:  python scripts/gen.py --file script.txt "
          f"--voice {args.name} --out output/vo.wav")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
