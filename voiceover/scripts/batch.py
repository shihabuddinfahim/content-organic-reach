#!/usr/bin/env python
"""
Batch voiceover: every .txt in scripts/queue/ -> output/<name>.wav
Loads the model ONCE, so N scripts cost far less than N separate runs.
"""
import argparse, os, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("HF_HOME", str(ROOT / ".hf"))

import numpy as np
import soundfile as sf
import torch
from omnivoice import OmniVoice, VoiceClonePrompt

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen import SR, pick_device, split_script  # reuse the same logic


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", default="scripts/queue")
    ap.add_argument("--out-dir", default="output")
    ap.add_argument("--ref-audio")
    ap.add_argument("--ref-text")
    ap.add_argument("--instruct")
    ap.add_argument("--voice", help="saved profile name (refs/<name>.pt)")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--steps", type=int, default=32)
    ap.add_argument("--pause", type=float, default=0.28)
    ap.add_argument("--max-chars", type=int, default=220)
    ap.add_argument("--device", default="auto")
    ap.add_argument("--model", default="k2-fsa/OmniVoice")
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    queue = sorted(Path(args.queue).glob("*.txt"))
    if not queue:
        print(f"No .txt files in {args.queue}")
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    device, dtype = pick_device(args.device)
    print(f"device={device} files={len(queue)}")
    model = OmniVoice.from_pretrained(args.model, device_map=device, dtype=dtype)

    kwargs: dict = {"num_step": args.steps, "speed": args.speed}
    if args.voice:
        prof = ROOT / "refs" / f"{args.voice}.pt"
        if not prof.exists():
            print(f"No such voice profile: {prof}")
            return 1
        kwargs["voice_clone_prompt"] = VoiceClonePrompt.load(str(prof))
    elif args.ref_audio:
        kwargs["ref_audio"] = args.ref_audio
        if args.ref_text:
            kwargs["ref_text"] = args.ref_text
    elif args.instruct:
        kwargs["instruct"] = args.instruct

    silence = np.zeros(int(SR * args.pause), dtype=np.float32)
    ok, skipped, failed = 0, 0, []

    for path in queue:
        dest = out_dir / f"{path.stem}.wav"
        if dest.exists() and not args.overwrite:
            print(f"- skip {path.stem} (exists)")
            skipped += 1
            continue

        text = path.read_text(encoding="utf-8").strip()
        if not text:
            print(f"- skip {path.stem} (empty)")
            skipped += 1
            continue

        t0 = time.time()
        try:
            pieces = []
            chunks = split_script(text, args.max_chars)
            for i, chunk in enumerate(chunks, 1):
                pieces.append(np.asarray(model.generate(text=chunk, **kwargs)[0],
                                         dtype=np.float32))
                if i < len(chunks):
                    pieces.append(silence)
            wave = np.concatenate(pieces)
            sf.write(dest, wave, SR)
            print(f"+ {path.stem}: {len(wave)/SR:.1f}s audio in {time.time()-t0:.1f}s")
            ok += 1
        except Exception as exc:                     # keep the queue moving
            print(f"! {path.stem} FAILED: {exc}")
            failed.append(path.stem)

    print(f"\ndone: {ok} rendered, {skipped} skipped, {len(failed)} failed")
    if failed:
        print("failed:", ", ".join(failed))
    return 0 if not failed else 2


if __name__ == "__main__":
    raise SystemExit(main())
