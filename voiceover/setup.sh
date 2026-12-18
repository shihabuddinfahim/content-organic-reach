#!/usr/bin/env bash
# One-command OmniVoice setup. Works on Linux, macOS (Apple Silicon) and WSL.
#   bash voiceover/setup.sh
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

PY="${PYTHON:-python3}"
command -v "$PY" >/dev/null || { echo "python3 not found"; exit 1; }

echo "==> creating venv (.venv)"
"$PY" -m venv .venv
./.venv/bin/python -m pip install -q --upgrade pip

echo "==> detecting accelerator"
if command -v nvidia-smi >/dev/null 2>&1; then
  echo "    NVIDIA GPU found - installing CUDA build"
  ./.venv/bin/pip install -q torch torchaudio --extra-index-url https://download.pytorch.org/whl/cu128
elif [[ "$(uname -s)" == "Darwin" && "$(uname -m)" == "arm64" ]]; then
  echo "    Apple Silicon - installing MPS build"
  ./.venv/bin/pip install -q torch torchaudio
else
  echo "    no GPU - installing CPU build"
  ./.venv/bin/pip install -q torch torchaudio --extra-index-url https://download.pytorch.org/whl/cpu
fi

echo "==> installing omnivoice"
./.venv/bin/pip install -q omnivoice soundfile

echo "==> downloading model weights (~3.3 GB, one time)"
HF_HOME="$HERE/.hf" ./.venv/bin/python - <<'PY'
import os
from huggingface_hub import snapshot_download
print(snapshot_download("k2-fsa/OmniVoice", max_workers=4))
PY

echo
echo "Done. Test it:"
echo "  cd $HERE"
echo "  ./.venv/bin/python scripts/gen.py --file scripts/queue/test-bangla.txt --out output/test.wav"
