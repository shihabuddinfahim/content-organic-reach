#!/usr/bin/env bash
# Render one script to WAV + MP3.
#   bash voiceover/make-vo.sh scripts/queue/video-01.txt [extra gen.py flags...]
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

SCRIPT="${1:?usage: make-vo.sh <script.txt> [flags...]}"
shift || true
NAME="$(basename "${SCRIPT%.*}")"

export HF_HOME="$HERE/.hf"
./.venv/bin/python scripts/gen.py --file "$SCRIPT" --out "output/$NAME.wav" "$@"

if command -v ffmpeg >/dev/null 2>&1; then
  ffmpeg -y -loglevel error -i "output/$NAME.wav" -codec:a libmp3lame -b:a 192k "output/$NAME.mp3"
  echo "output/$NAME.mp3"
else
  echo "ffmpeg not installed - WAV only: output/$NAME.wav"
fi
