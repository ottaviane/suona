"""Registered Italian Piper voices; lightweight enough for help/catalog output."""
from pathlib import Path

from i18n import language, tr

DEFAULT_VOICE = 'PAOLA'
DEFAULT_VOICES = {
    'LESSAC': {'gender':'femminile','quality':'medium','language':'en','file':'en_US-lessac-medium.onnx',
               'source':'https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/lessac/medium'},
    'SIWIS': {'gender':'femminile','quality':'medium','language':'fr','file':'fr_FR-siwis-medium.onnx',
              'source':'https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/siwis/medium'},'it':'PAOLA','en':'LESSAC','fr':'SIWIS'}
def default_voice():return DEFAULT_VOICES[language()]
VOICES = {
    'LESSAC': {'gender':'femminile','quality':'medium','language':'en','file':'en_US-lessac-medium.onnx',
               'source':'https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/lessac/medium'},
    'SIWIS': {'gender':'femminile','quality':'medium','language':'fr','file':'fr_FR-siwis-medium.onnx',
              'source':'https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/siwis/medium'},
    'PAOLA': {'gender':'femminile', 'quality':'medium', 'file':'it_IT-paola-medium.onnx',
              'source':'https://huggingface.co/rhasspy/piper-voices/tree/main/it/it_IT/paola/medium'},
    'SERENA': {'gender':'femminile', 'quality':'high', 'file':'it_IT-serena-high.onnx',
               'source':'https://huggingface.co/rhasspy/piper-voices/tree/main/it/it_IT/serena/high'},
    'UGO': {'gender':'maschile', 'quality':'medium', 'file':'it_IT-ugo-medium.onnx',
            'source':'https://huggingface.co/Einrich99/PiperTTS-UGO-Italian'},
    'MIRO': {'gender':'maschile', 'quality':'medium', 'file':'it_IT-miro-medium.onnx',
             'source':'https://huggingface.co/Phoonnx/pipertts_it-IT_miro'},
    'GIORGIO': {'gender':'maschile', 'quality':'high', 'file':'it_IT-giorgio-high.onnx',
                'source':'https://huggingface.co/ruslanmv/hp-piper-voices/tree/main/it/it_IT/giorgio/high'},
    'DII': {'gender':'femminile','quality':'medium','file':'it_IT-dii-medium.onnx',
            'source':'https://huggingface.co/Phoonnx/pipertts_it-IT_dii'},
    'RICCARDO': {'gender':'maschile','quality':'x_low','file':'it_IT-riccardo-x_low.onnx',
                 'source':'https://huggingface.co/rhasspy/piper-voices/tree/main/it/it_IT/riccardo/x_low'},
}

def normalize_voice(name):
    name = name.upper()
    if name not in VOICES:
        raise ValueError(tr('voce non valida: usare ') + ', '.join(VOICES))
    return name


def vocal_path(theme, voice=DEFAULT_VOICE):
    name=normalize_voice(voice)
    directory=Path.home()/'.local/share/suona/vocals'
    return directory/f'{theme}.wav' if name==DEFAULT_VOICE else directory/name/f'{theme}.wav'


def print_voices():
    print('\n'+tr('Voci disponibili (--voce=NOME):'))
    for name, voice in VOICES.items():
        default=' — '+tr('predefinita') if name==default_voice() else ''
        from voice_profiles import get_profile
        profile=get_profile(name)
        tuning=tr(" — durata sillabe ×{scale:.2f}, pausa {pause:.2f}s",scale=profile["length_scale"],pause=profile.get("sentence_silence",0)) if profile else " — "+tr("impostazioni originali")
        print(f'  {name:9} {tr(voice["gender"]):10} Piper {voice["quality"]}{default}{tuning} [{voice.get("language","it")}]')
    print(tr('  Profili per voce: ridurre il fattore durata accelera, aumentarlo rallenta.'))
    print(tr('  La scelta non attiva il parlato: usare --vocal e/o --speak-message.')+'\n')


if __name__=='__main__':
    print_voices()
