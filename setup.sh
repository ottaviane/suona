#!/usr/bin/env bash
# Prepare a fresh checkout. No sudo, service startup or audio playback.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
translate() { /usr/bin/python3 i18n.py "$1"; }
say() { local fmt; fmt=$(translate "$1"); shift; printf -- "$fmt" "$@"; }
for tool in python3 ffmpeg; do
    command -v "$tool" >/dev/null || { say 'Dipendenza mancante: %s (vedere README.md)' "$tool" >&2; exit 1; }
done
/usr/bin/python3 -c 'import sys; from i18n import tr; assert sys.version_info >= (3,12), tr("Richiesto Python 3.12 o successivo")'
python3 -m venv .venv-voice
.venv-voice/bin/python -m pip install -r requirements-voice.txt
python3 -B download_voices.py
python3 -B generate_alarms.py
for voice in PAOLA SERENA UGO MIRO GIORGIO DII RICCARDO LESSAC SIWIS; do
    .venv-voice/bin/python -B generate_vocals.py --voce="$voice"
done
say 'Asset pronti. Per installare: ./install.sh\n'
