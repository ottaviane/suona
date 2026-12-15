#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
translate() { /usr/bin/python3 i18n.py "$1"; }
say() { local fmt; fmt=$(translate "$1"); shift; printf -- "$fmt" "$@"; }
/usr/bin/python3 -c 'from gi.repository import Gio, GLib'
if [[ ! -x .venv-voice/bin/python || ! -f alarms/manifest.json || ! -f vocals/SUCCESS.wav ]]; then
    say 'Preparare prima gli asset con ./setup.sh (vedere README.md).'  >&2
    exit 1
fi
for voice in PAOLA SERENA UGO MIRO GIORGIO DII RICCARDO LESSAC SIWIS; do
    /usr/bin/python3 -c 'from pathlib import Path; import sys; from i18n import tr; from voice_catalog import VOICES; p=Path("voice-models")/VOICES[sys.argv[1]]["file"]; assert p.is_file() and Path(str(p)+".json").is_file(), tr("Modello mancante: eseguire ./setup.sh")' "$voice"
done
install -d "$HOME/.local/bin" "$HOME/.config/systemd/user" "$HOME/.local/share/suona/alarms" "$HOME/.local/lib/suona" "$HOME/.local/share/suona/vocals"
if systemctl --user is-active --quiet suona.service; then
    say 'Arrestare prima la versione installata con suona --stop.'  >&2
    exit 1
fi
install -m 0644 vocals/*.wav "$HOME/.local/share/suona/vocals/"
install -m 0644 positive-melody.wav "$HOME/.local/share/suona/positive-melody.wav"
install -m 0644 alarms/*.wav alarms/manifest.json "$HOME/.local/share/suona/alarms/"
install -m 0644 test-icon.svg "$HOME/.local/share/suona/test-icon.svg"
install -m 0644 notification_view.py "$HOME/.local/lib/suona/notification_view.py"
install -m 0644 i18n.py "$HOME/.local/lib/suona/i18n.py"
for lang in it en fr; do
    install -d "$HOME/.local/share/suona/locales/$lang"
    install -m 0644 "locales/$lang/"* "$HOME/.local/share/suona/locales/$lang/"
done
install -m 0644 message_history.py "$HOME/.local/lib/suona/message_history.py"
for voice in SERENA UGO MIRO GIORGIO DII RICCARDO LESSAC SIWIS; do
    install -d "$HOME/.local/share/suona/vocals/$voice"
    install -m 0644 "vocals/$voice/"*.wav "$HOME/.local/share/suona/vocals/$voice/"
done
install -m 0644 voice-profiles.json "$HOME/.local/share/suona/voice-profiles.json"
install -m 0644 VERSION "$HOME/.local/share/suona/VERSION"
install -m 0644 voice_profiles.py "$HOME/.local/lib/suona/voice_profiles.py"
install -m 0644 voice_catalog.py "$HOME/.local/lib/suona/voice_catalog.py"
install -m 0644 speech.py "$HOME/.local/lib/suona/speech.py"
/usr/bin/python3 - <<'CONFIG'
import json
from pathlib import Path
root=Path.cwd()
from voice_catalog import VOICES
target=Path.home()/'.local/share/suona/tts.json'
data={'python':str(root/'.venv-voice/bin/python'),'model':str(root/'voice-models/it_IT-paola-medium.onnx'),
      'default':'PAOLA','voices':{name:{**info,'model':str(root/'voice-models'/info['file'])} for name,info in VOICES.items()}}
temporary=target.with_suffix('.tmp')
temporary.write_text(json.dumps(data,ensure_ascii=False))
temporary.replace(target)
CONFIG
install -m 0644 alarms.py "$HOME/.local/lib/suona/alarms.py"
install -m 0644 theme_profiles.py "$HOME/.local/lib/suona/theme_profiles.py"
install -m 0644 worker.py "$HOME/.local/lib/suona/worker.py"
install -m 0755 suona "$HOME/.local/bin/suona"
install -m 0644 suona.service "$HOME/.config/systemd/user/suona.service"
systemctl --user daemon-reload
say 'Installato: %s/.local/bin/suona\n' "$HOME"
