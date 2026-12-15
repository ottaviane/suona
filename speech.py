"""Private offline message renderer, using the configured Piper environment."""
import json
from pathlib import Path
from i18n import tr
import subprocess
import sys
import tempfile
import wave
from voice_profiles import get_profile,synthesis_parameters,write_speech_wave
from voice_catalog import normalize_voice, DEFAULT_VOICE, default_voice


def prepare_message(text, output, voice=None):
    voice=normalize_voice(voice or default_voice())
    settings = json.loads((Path.home()/'.local/share/suona/tts.json').read_text())
    model=settings.get('voices',{}).get(voice,{}).get('model')
    if model is None and voice==DEFAULT_VOICE:model=settings['model']
    if not model:raise RuntimeError(tr('Voce {_0} non installata: eseguire install.sh', _0=voice))
    subprocess.run([settings['python'], str(Path(__file__).resolve()), '--render',
                    model, str(output), json.dumps(get_profile(voice))], input=text, text=True, check=True, timeout=120)
    return Path(output)


if __name__ == '__main__':
    from piper_tts import PiperVoice,SynthesisConfig
    if len(sys.argv) not in (4,5) or sys.argv[1] != '--render':
        raise SystemExit(tr('renderer privato suona'))
    model, output = sys.argv[2:4]
    parameters=json.loads(sys.argv[4]) if len(sys.argv)==5 else {}
    synthesis=synthesis_parameters(parameters)
    config=SynthesisConfig(**synthesis) if synthesis else None
    text = sys.stdin.read()
    if not text.strip():
        raise SystemExit(tr('messaggio vuoto'))
    voice = PiperVoice.load(model)
    with tempfile.TemporaryDirectory(prefix='.speech-', dir=str(Path(output).parent)) as temporary:
        raw = Path(temporary)/'raw.wav'
        with wave.open(str(raw),'wb') as sound:
            voice.synthesize_wav(text, sound,syn_config=config)
        write_speech_wave(raw,output,parameters)
