"""Silent checks that do not require the desktop, Piper or downloaded models."""
import os
os.environ['SUONA_LANG']='it'
import ast
import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile

from alarms import choose_alarm, load_library, selection_ids
from download_voices import DOWNLOADS
from generate_alarms import generate
from theme_profiles import THEMES
from voice_catalog import VOICES

root = Path(__file__).resolve().parent
assert set(DOWNLOADS) == set(VOICES)
for name, specification in DOWNLOADS.items():
    assert specification[2] == VOICES[name]['file']
for path in root.glob('*.py'):
    ast.parse(path.read_text(), filename=str(path))
subprocess.run(['bash', '-n', 'suona', 'install.sh', 'setup.sh'], cwd=root, check=True)

with tempfile.TemporaryDirectory(prefix='suona-distribution-') as temporary:
    directory = Path(temporary) / 'alarms'
    with contextlib.redirect_stdout(io.StringIO()):
        generate(directory)
    library = load_library(directory)
    manifest = json.loads((directory / 'manifest.json').read_text())
    expected = json.loads((root / 'alarms/manifest.json').read_text())
    assert manifest == expected, 'Il manifest distribuito non corrisponde al generatore'
    assert len(library) == 84
    assert len({row['sha256'] for row in manifest['alarms']}) == 84
    assert (directory.parent / 'positive-melody.wav').is_file()
    for theme in THEMES:
        ids = selection_ids(library, theme=theme)
        assert len(ids) == 12
        for index, number in enumerate(ids, 1):
            assert choose_alarm(library, theme=f'{theme}.{index}').id == number

print('PASS: sintassi, download di tutte le voci, 84 melodie rigenerate e indici dei temi')
