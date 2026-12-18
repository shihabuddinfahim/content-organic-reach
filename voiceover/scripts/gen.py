#!/usr/bin/env python
"""
OmniVoice voiceover generator — tuned for video production.

Modes
  clone  : --ref-audio (+ optional --ref-text)   -> your own voice
  design : --instruct "female, low pitch"        -> described voice
  auto    : neither                              -> model picks a voice

Long scripts are split into sentences (Bangla '।' included), rendered one by
one and joined with a short pause, so pacing stays natural for video.
"""
import argparse, os, re, sys, time
from pathlib import Path

os.environ.setdefault("HF_HOME", str(Path(__file__).resolve().parent.parent / ".hf"))

import numpy as np
import soundfile as sf
import torch
from omnivoice import OmniVoice, VoiceClonePrompt

SR = 24000
# Bangla danda, Devanagari danda, and latin sentence enders
SENT_END = re.compile(r"(?<=[।॥.!?])\s+")


def pick_device(requested: str) -> tuple[str, torch.dtype]:
    if requested != "auto":
        dev = requested
    elif torch.cuda.is_available():
        dev = "cuda:0"
    elif getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        dev = "mps"
    else:
        dev = "cpu"
    # fp16 only pays off on CUDA; CPU needs fp32 for stable, correct math
    dtype = torch.float16 if dev.startswith("cuda") else torch.float32
    return dev, dtype


def split_script(text: str, max_chars: int) -> list[str]:
    """Split into render-sized chunks on sentence boundaries."""
    sentences = [s.strip() for s in SENT_END.split(text.strip()) if s.strip()]
    chunks, buf = [], ""
    for s in sentences:
        if buf and len(buf) + len(s) + 1 > max_chars:
            chunks.append(buf)
            buf = s
        else:
            buf = f"{buf} {s}".strip()
    if buf:
        chunks.append(buf)
    return chunks or [text.strip()]


def main() -> int:
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="inline text to speak")
    src.add_argument("--file", help="path to a .txt script (UTF-8)")

    ap.add_argument("--out", default="output/voiceover.wav")
    ap.add_argument("--ref-audio", help="3-10s reference clip -> voice cloning")
    ap.add_argument("--ref-text", help="transcript of the reference clip "
                                      "(omit and Whisper transcribes it)")
    ap.add_argument("--instruct", help='voice design, e.g. "male, low pitch"')
    ap.add_argument("--voice", help="saved profile name from make_voice.py "
                                    "(looks for refs/<name>.pt)")

    ap.add_argument("--speed", type=float, default=1.0, help=">1 faster, <1 slower")
    ap.add_argument("--steps", type=int, default=32, help="diffusion steps; 16 = faster")
    ap.add_argument("--pause", type=float, default=0.28, help="seconds between chunks")
    ap.add_argument("--max-chars", type=int, default=220, help="chunk size")
    ap.add_argument("--device", default="auto", help="auto|cpu|cuda:0|mps|xpu")
    ap.add_argument("--model", default="k2-fsa/OmniVoice")
    args = ap.parse_args()

    text = Path(args.file).read_text(encoding="utf-8") if args.file else args.text
    text = text.strip()
    if not text:
        print("Script is empty.", file=sys.stderr)
        return 1

    device, dtype = pick_device(args.device)
    chunks = split_script(text, args.max_chars)
    print(f"device={device} dtype={dtype} chunks={len(chunks)} chars={len(text)}")

    t0 = time.time()
    model = OmniVoice.from_pretrained(args.model, device_map=device, dtype=dtype)
    print(f"model loaded in {time.time() - t0:.1f}s")

    kwargs: dict = {"num_step": args.steps, "speed": args.speed}
    if args.voice:
        prof = Path(__file__).resolve().parent.parent / "refs" / f"{args.voice}.pt"
        if not prof.exists():
            print(f"No such voice profile: {prof}", file=sys.stderr)
            return 1
        kwargs["voice_clone_prompt"] = VoiceClonePrompt.load(str(prof))
        mode = f"clone:{args.voice}"
    elif args.ref_audio:
        kwargs["ref_audio"] = args.ref_audio
        if args.ref_text:
            kwargs["ref_text"] = args.ref_text
        mode = "clone"
    elif args.instruct:
        kwargs["instruct"] = args.instruct
        mode = "design"
    else:
        mode = "auto"
    print(f"mode={mode}")

    silence = np.zeros(int(SR * args.pause), dtype=np.float32)
    pieces: list[np.ndarray] = []
    gen_start = time.time()

    for i, chunk in enumerate(chunks, 1):
        c0 = time.time()
        audio = model.generate(text=chunk, **kwargs)[0]
        pieces.append(np.asarray(audio, dtype=np.float32))
        if i < len(chunks):
            pieces.append(silence)
        secs = len(audio) / SR
        took = time.time() - c0
        print(f"  [{i}/{len(chunks)}] {secs:5.1f}s audio in {took:5.1f}s "
              f"(RTF {took / max(secs, 1e-6):.2f})  {chunk[:48]}...")

    wave = np.concatenate(pieces)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, wave, SR)

    total = len(wave) / SR
    print(f"\nWrote {out}  |  {total:.1f}s audio  |  "
          f"{time.time() - gen_start:.1f}s render  |  "
          f"RTF {(time.time() - gen_start) / total:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
