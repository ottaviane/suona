#!/usr/bin/env bash
# Prepare a fresh checkout. No sudo, service startup or audio playback.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
for tool in python3 ffmpeg; do
    command -v "$tool" >/dev/null || { echo "Dipendenza mancante: $tool (vedere README.md)" >&2; exit 1; }
done
/usr/bin/python3 -c 'import sys; assert sys.version_info >= (3,12), "Richiesto Python 3.12 o successivo"'
python3 -m venv .venv-voice
.venv-voice/bin/python -m pip install -r requirements-voice.txt
python3 -B download_voices.py
python3 -B generate_alarms.py
for voice in PAOLA SERENA UGO MIRO GIORGIO DII RICCARDO; do
    .venv-voice/bin/python -B generate_vocals.py --voce="$voice"
done
printf 'Asset pronti. Per installare: ./install.sh\n'
