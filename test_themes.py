#!/usr/bin/env python3
"""Theme/audio integration checks. No audible --demo is launched by this suite."""
import os
os.environ['SUONA_LANG']='it'
from array import array
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch
import wave

from alarms import choose_alarm, demo_ids, load_library, selection_ids
from theme_profiles import ALARM_THEMES, DEFAULT_THEME, PROFILES, THEMES
import worker

EXE = str(Path.home() / '.local/bin/suona')
DATA = Path.home() / '.local/share/suona/alarms'
STATE = Path('/run/user') / str(os.getuid()) / 'suona'
results = []

def passed(message):
    results.append(message)
    print('PASS:', message, flush=True)

def run(*args, expected=0):
    p = subprocess.run([EXE, *args], capture_output=True, text=True, timeout=9)
    assert p.returncode == expected, (args, p.stdout, p.stderr)
    return p.stdout

def prop(name):
    return subprocess.check_output(['systemctl', '--user', 'show', 'suona.service', '-p', name, '--value'], text=True).strip()

def snapshot():
    try:
        return json.loads((STATE / 'status.json').read_text())
    except FileNotFoundError:
        return None

def until(predicate, seconds=4):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        value = predicate()
        if value:
            return value
        time.sleep(.1)
    raise AssertionError('Condizione non soddisfatta entro il tempo previsto')

def stopped(seconds=15):
    until(lambda: prop('ActiveState') == 'inactive', seconds)
    assert prop('Result') == 'success'
    assert prop('MainPID') == '0'
    assert not STATE.exists()

def messages(invocation):
    rows = subprocess.check_output(['journalctl', '--user', f'_SYSTEMD_INVOCATION_ID={invocation}', '-o', 'json', '--no-pager'], text=True)
    return [json.loads(row).get('MESSAGE', '') for row in rows.splitlines()]

def energy(pcm, rate, start, duration, midi):
    start, size = round(start * rate), round(duration * rate)
    coefficient = 2 * math.cos(2 * math.pi * 440 * 2 ** ((midi - 69) / 12) / rate)
    previous = before = 0.0
    for i, value in enumerate(pcm[start:start + size]):
        value *= .5 - .5 * math.cos(2 * math.pi * i / (size - 1))
        current = value + coefficient * previous - before
        before, previous = previous, current
    return previous * previous + before * before - coefficient * previous * before

try:
    run('--stop')
    library = load_library()
    catalog = json.loads((DATA / 'manifest.json').read_text())['alarms']
    fingerprints = set()
    for item in catalog:
        assert item['theme'] == ALARM_THEMES[item['id']]
        assert item['timbre'] == PROFILES[item['theme']]['timbre']
        assert 4 <= len(item['notes']) <= 10
        for note in item['notes']:
            assert note['midi'] % 12 in {0, 2, 4, 5, 7, 9, 11}
        assert item['accompaniment']
        for chord in item['accompaniment']:
            assert len(chord['voices']) >= 3
            assert all(voice['midi'] % 12 in {0, 2, 4, 5, 7, 9, 11} for voice in chord['voices'])
        path = DATA / item['file']
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest == item['sha256']
        fingerprints.add(digest)
        with wave.open(str(path)) as sound:
            rate = sound.getframerate()
            assert sound.getnchannels() == 1 and sound.getsampwidth() == 2
            duration = sound.getnframes() / rate
            pcm = array('h', sound.readframes(sound.getnframes()))
        if sys.byteorder != 'little':
            pcm.byteswap()
        assert 3 <= duration <= 4.5
        assert max(abs(value) for value in pcm) / 32767 < .6
        for index, note in enumerate(item['notes']):
            start = note['onset'] + .025
            length = min(.10, note['duration'] - .04)
            detected = max(range(45, 109), key=lambda midi: energy(pcm, rate, start, length, midi))
            assert detected == note['midi'], (item['id'], index, detected, note['midi'])
        # A chord root below the first melody note must really exist in the PCM.
        root = item['accompaniment'][0]['voices'][0]
        length = min(.28, root['duration'] - .01)
        chord_power = energy(pcm, rate, root['onset'], length, root['midi'])
        lead_power = energy(pcm, rate, root['onset'], length, item['notes'][0]['midi'])
        off_pitch = energy(pcm, rate, root['onset'], length, root['midi'] + 1)
        assert chord_power > max(lead_power * .0001, off_pitch * 1.5), item['id']
    assert len(fingerprints) == 84
    assert len({profile['timbre'] for profile in PROFILES.values()}) == 7
    assert len({tuple(profile['partials']) for profile in PROFILES.values()}) == 7
    for theme in THEMES:
        expected = PROFILES[theme]['alarms']
        assert selection_ids(library, theme=theme) == expected
        previous = None
        for _ in range(20):
            chosen = choose_alarm(library, previous=previous, theme=theme)
            assert chosen.id in expected and chosen.id != previous
            previous = chosen.id
    with patch('alarms.RANDOM.choice', side_effect=lambda values: values[0]):
        assert choose_alarm(library, 0, theme='ERROR').id == 1
    assert choose_alarm(library, 7, theme='ERROR').theme == 'INFO'
    passed('84 WAV con melodia e accordi realmente presenti: fondamentali corrette, note naturali, 7 timbri distinti, assenza di clipping e gruppi completi')
    passed('selezione dal tema senza ripetizioni consecutive; --alarm positivo e --alarm=0 prevalgono su --theme')

    # Verify both demo schedules with a virtual clock/player; no audible show is started.
    for theme_filter in (None, 'ERROR'):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            config = home / '.config/suona'
            config.mkdir(parents=True)
            runtime = home / 'runtime'
            (runtime / 'suona').mkdir(parents=True)
            settings = {'alarm': '0', 'theme': theme_filter or DEFAULT_THEME,
                        'theme-explicit': '1' if theme_filter else '0', 'selection': 'theme', 'mode': 'demo'}
            for key, value in settings.items():
                (config / key).write_text(value)
            virtual = [0.0]
            with patch.object(worker.Path, 'home', return_value=home), patch.dict(os.environ, {'XDG_RUNTIME_DIR': str(runtime)}), patch('worker.clock', side_effect=lambda: virtual[0]):
                instance = worker.Worker(20, 20)
                instance.log = lambda message: None
                seen = []
                class Player:
                    def __init__(self, end): self.end = end
                    def poll(self): return 0 if virtual[0] >= self.end else None
                    def wait(self): return 0
                def start():
                    seen.append(instance.current_alarm.id)
                    instance.audio_end = virtual[0] + instance.duration
                    instance.audio = Player(instance.audio_end)
                instance.start_player = start
                for _ in range(5000):
                    if not instance.tick():
                        break
                    status = json.loads((runtime / 'suona/status.json').read_text())
                    assert status['theme'] == library[status['alarm']].theme
                    assert status['seconds_remaining'] >= 1
                    virtual[0] += .1
                else:
                    raise AssertionError('demo simulata non terminata')
                assert seen == demo_ids(library, theme_filter)
                assert instance.completed == instance.count == len(seen)
    passed('scheduler demo verificato con clock/player virtuali: tutte le 84 o solo ERROR, ordine corretto, ETA e arresto finale; nessuna demo acustica avviata')

    for args in [('--start', '--theme='), ('--start', '--theme=INVALID'), ('--start', '--theme'),
                 ('--start', '--theme=ERROR', '--theme=SUCCESS'), ('--theme=ERROR',),
                 ('--stop', '--theme=INFO'), ('--status', '--theme=WAIT')]:
        run(*args, expected=1)
    help_text = run('--help')
    assert '--theme=TEMA' in help_text and 'Predefinito: INFO' in help_text
    assert all(theme in help_text for theme in THEMES)
    passed('validazione tema, duplicati/valori mancanti, comandi ammessi e help aggiornato')

    for theme in THEMES:
        output = run('--test', '--theme', theme.lower())
        assert f'Tema {theme} · Suoneria' in output, output
        passed(f'audio desktop reale --test --theme={theme}: timbro e accompagnamento del tema riprodotti')

    run('--start', '--test-mode', '--theme=error', '--count=2', '--interval=1', '--message=Collaudo tema ERROR')
    invocation = prop('InvocationID')
    status = until(lambda: (s := snapshot()) and s['theme'] == 'ERROR' and s)
    assert status['selection'] == 'theme'
    assert status['alarm'] in PROFILES['ERROR']['alarms']
    assert 'Tema ERROR' in status['body']
    pid = prop('MainPID')
    run('--start', '--test-mode', '--alarm=7', '--theme=SUCCESS')
    assert prop('MainPID') == pid
    assert snapshot()['theme_requested'] == 'ERROR'
    stopped()
    logs = messages(invocation)
    assert sum(line.startswith('Segnale:') for line in logs) == 2
    assert sum(line.startswith('Tema: ERROR') for line in logs) == 2
    assert any(line.startswith('Notifica chiusa:') for line in logs)
    passed('servizio reale ERROR: scelta nel gruppo, popup tematizzato, avvio idempotente, due riproduzioni complete e chiusura notifica')

    run('--start', '--test-mode', '--theme=ERROR', '--alarm=7', '--count=1')
    status = until(lambda: (s := snapshot()) and s['selection'] == 'alarm' and s)
    assert status['alarm'] == 7 and status['theme'] == 'INFO' and status['theme_requested'] == 'ERROR'
    stopped()
    passed('precedenza manuale reale: --alarm=7 --theme=ERROR riproduce e mostra INFO, il tema effettivo della suoneria 7')

    run('--start', '--test-mode', '--count=1')
    status = until(lambda: (s := snapshot()) and s)
    assert status['theme'] == 'INFO' and status['selection'] == 'theme'
    assert status['alarm'] in PROFILES['INFO']['alarms']
    stopped()
    passed('senza --alarm e --theme viene selezionata una suoneria INFO')
finally:
    run('--stop')
Path('TEST-THEMES-RESULTS.txt').write_text('\n'.join(results) + '\n')
