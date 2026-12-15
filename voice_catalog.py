"""Registered Italian Piper voices; lightweight enough for help/catalog output."""
from pathlib import Path

DEFAULT_VOICE = 'PAOLA'
VOICES = {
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
        raise ValueError('voce non valida: usare ' + ', '.join(VOICES))
    return name


def vocal_path(theme, voice=DEFAULT_VOICE):
    name=normalize_voice(voice)
    directory=Path.home()/'.local/share/suona/vocals'
    return directory/f'{theme}.wav' if name==DEFAULT_VOICE else directory/name/f'{theme}.wav'


def print_voices():
    print('\nVoci italiane disponibili (--voce=NOME):')
    for name, voice in VOICES.items():
        default=' — predefinita' if name==DEFAULT_VOICE else ''
        from voice_profiles import get_profile
        profile=get_profile(name)
        tuning=f" — durata sillabe ×{profile['length_scale']:.2f}, pausa {profile.get('sentence_silence',0):.2f}s" if profile else ' — impostazioni originali'
        print(f'  {name:9} {voice["gender"]:10} Piper {voice["quality"]}{default}{tuning}')
    print('  Profili per voce: ridurre il fattore durata accelera, aumentarlo rallenta.')
    print('  La scelta non attiva il parlato: usare --vocal e/o --speak-message.\n')


if __name__=='__main__':
    print_voices()
