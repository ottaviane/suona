"""Local, offline translations shared by Bash, Python and the desktop worker."""
from functools import lru_cache
import json
import os
import re
import stat
import tempfile
from pathlib import Path
import sys

LANGUAGES = ('it', 'en', 'fr')

def preference_path():
    return Path.home()/'.config/suona/preferred-language'

def preferred_language():
    try:
        fd = os.open(preference_path(), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return None
    with os.fdopen(fd) as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):return None
        code = stream.read(16).strip().lower()
    return code if code in LANGUAGES else None

def set_language(value):
    code = value.lower()
    if code not in (*LANGUAGES, 'auto'):
        raise ValueError(tr('lingua non valida: usare IT, EN, FR o auto'))
    path = preference_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if code == 'auto':
        path.unlink(missing_ok=True)
    else:
        fd, temporary = tempfile.mkstemp(prefix='.preferred-language-', dir=path.parent)
        try:
            with os.fdopen(fd, 'w') as stream:
                stream.write(code+'\n')
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, path)
        finally:
            Path(temporary).unlink(missing_ok=True)
    return code

def language():
    value = os.environ.get('SUONA_LANG') or preferred_language()
    if not value:
        value = next((os.environ[k] for k in ('LC_ALL','LC_MESSAGES','LANG') if os.environ.get(k)), 'en')
    code = value.lower().split('_')[0].split('-')[0].split('.')[0]
    return code if code in LANGUAGES else 'en'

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
    if len(sys.argv) == 3 and sys.argv[1] == '--set-language':
        try:
            code = set_language(sys.argv[2])
            os.environ.pop('SUONA_LANG', None)
            print(tr('Lingua automatica ripristinata: {code}.',code=language().upper()) if code=='auto'
                  else tr('Lingua predefinita salvata: {code}.',code=code.upper()))
        except (ValueError, OSError) as error:
            print(f'suona: {error}',file=sys.stderr)
            sys.exit(1)
    elif sys.argv[1:] == ['--language']:
        print(language())
    else:
        # Preserve printf escapes/newlines exactly for the Bash caller.
        sys.stdout.write(tr(sys.argv[1]))
