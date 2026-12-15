"""Local, offline translations shared by Bash, Python and the desktop worker."""
from functools import lru_cache
import json
import os
import re
from pathlib import Path
import sys

LANGUAGES = ('it', 'en', 'fr')

def language():
    value = os.environ.get('SUONA_LANG')
    if not value:
        value = next((os.environ[k] for k in ('LC_ALL','LC_MESSAGES','LANG') if os.environ.get(k)), 'it')
    code = value.lower().split('_')[0].split('-')[0].split('.')[0]
    return code if code in LANGUAGES else 'it'

def locale_directory():
    source = Path(__file__).with_name('locales')
    return source if source.is_dir() else Path.home()/'.local/share/suona/locales'

@lru_cache(maxsize=3)
def catalog(code):
    return json.loads((locale_directory()/code/'messages.json').read_text()) if code != 'it' else {}

def tr(text, **values):
    translated = catalog(language()).get(text, text)
    return translated.format(**values) if values else translated

def melody_name(name):
    match = re.fullmatch(r'(.+) — variazione (\d+)', name)
    if match:
        return tr('{theme} — variazione {number}', theme=tr(match[1]), number=match[2])
    return tr(name)

if __name__ == '__main__':
    if sys.argv[1:] == ['--language']:
        print(language())
    else:
        # Preserve printf escapes/newlines exactly for the Bash caller.
        sys.stdout.write(tr(sys.argv[1]))
