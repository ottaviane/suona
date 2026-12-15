#!/usr/bin/env python3
"""Validate the actual WAV library, then run fixed/random alarms and a full demo."""
import os
os.environ['SUONA_LANG']='it'
from array import array
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import wave

import gi
gi.require_version('Atspi', '2.0')
from gi.repository import Atspi

EXE = str(Path.home() / '.local/bin/suona')
DATA = Path.home() / '.local/share/suona/alarms'
STATE = Path('/run/user') / str(__import__('os').getuid()) / 'suona'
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
        if value := predicate():
            return value
        time.sleep(.1)
    raise AssertionError('Condizione non soddisfatta entro il tempo previsto')

def stopped(seconds=15):
    until(lambda: prop('ActiveState') == 'inactive', seconds)
    assert prop('Result') == 'success'
    assert prop('MainPID') == '0'
    assert not STATE.exists()

def logs(invocation):
    rows = subprocess.check_output(['journalctl', '--user', f'_SYSTEMD_INVOCATION_ID={invocation}', '-o', 'json', '--no-pager'], text=True)
    return [json.loads(row).get('MESSAGE', '') for row in rows.splitlines()]

def played(invocation):
    return [int(line.split()[1].split('/')[0]) for line in logs(invocation) if line.startswith('Suoneria: ')]

def ui_contains(phrase):
    def walk(node, depth=0):
        if depth > 18:
            return False
        try:
            if phrase in node.get_name():
                return True
            return any(walk(node.get_child_at_index(i), depth + 1) for i in range(node.get_child_count()))
        except Exception:
            return False
    root = Atspi.get_desktop(0)
    return any(walk(app) for i in range(root.get_child_count())
               if (app := root.get_child_at_index(i)).get_name() == 'gnome-shell')

def energy(samples, frequency, rate):
    coefficient = 2 * math.cos(2 * math.pi * frequency / rate)
    previous = before = 0.0
    for value in samples:
        current = value + coefficient * previous - before
        before, previous = previous, current
    return previous * previous + before * before - coefficient * previous * before

try:
    run('--stop')
    manifest = json.loads((DATA / 'manifest.json').read_text())
    catalog = manifest['alarms']
    assert [alarm['id'] for alarm in catalog] == list(range(1, 85))
    hashes, melodies, rhythms = set(), set(), set()
    for alarm in catalog:
        data = (DATA / alarm['file']).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        assert digest == alarm['sha256']
        hashes.add(digest)
        notes = alarm['notes']
        assert 4 <= len(notes) <= 10
        assert all(note['midi'] % 12 in {0, 2, 4, 5, 7, 9, 11} for note in notes)
        melodies.add(tuple(note['midi'] for note in notes))
        rhythms.add(tuple((note['duration'], note['pause']) for note in notes))
        with wave.open(str(DATA / alarm['file'])) as sound:
            assert sound.getnchannels() == 1 and sound.getsampwidth() == 2
            rate = sound.getframerate()
            duration = sound.getnframes() / rate
            pcm = array('h', sound.readframes(sound.getnframes()))
        if sys.byteorder != 'little':
            pcm.byteswap()
        assert 3 <= duration <= 4.5
        assert abs(duration - alarm['duration']) < 1 / rate
        assert .1 < max(abs(value) for value in pcm) / 32767 < .6
        for index, note in enumerate(notes):
            # Detect the real fundamental, not just the pitch described in the manifest.
            offset = round((note['onset'] + .025) * rate)
            count = round(min(.10, note['duration'] - .04) * rate)
            chunk = [pcm[offset + j] * (.5 - .5 * math.cos(2 * math.pi * j / (count - 1))) for j in range(count)]
            detected = max(range(45, 109), key=lambda midi: energy(chunk, 440 * 2 ** ((midi - 69) / 12), rate))
            assert detected == note['midi'], (alarm['id'], index, detected, note['midi'])
            if note['pause'] > .02 and index < len(notes) - 1:
                # Melodic rests can contain the new chord accompaniment.
                next_onset = note['onset'] + note['duration'] + note['pause']
                assert abs(next_onset - notes[index + 1]['onset']) < .000003
    assert len(hashes) == len(melodies) == len(rhythms) == 84
    assert (DATA / 'alarm-01.wav').read_bytes() == (DATA.parent / 'positive-melody.wav').read_bytes()
    passed('84 WAV distinti: 4..10 note ciascuno, fondamentali reali in Do maggiore, ritmi/pausa diversi, durata 3..4,5 s e nessun clipping')

    for args in [('--start', '--alarm=-1'), ('--start', '--alarm=85'),
                 ('--start', '--alarm=x'), ('--start', '--alarm=1.5'),
                 ('--start', '--alarm'), ('--start', '--alarm='),
                 ('--start', '--alarm=0', '--alarm=1'), ('--alarm=1',),
                 ('--demo', '--alarm=1'), ('--demo', '--count=20'),
                 ('--demo', '--interval=1'), ('--demo', '--start')]:
        run(*args, expected=1)
    passed('validazione intervallo 0..84, valori mancanti/duplicati e combinazioni incompatibili con --demo')

    before = time.monotonic()
    run('--start', '--test-mode', '--alarm', '7', '--count=2', '--interval=1')
    invocation = prop('InvocationID')
    first = until(lambda: (s := snapshot()) and s['alarm'] == 7 and s)
    label = f'Suoneria 7/84 · {catalog[6]["name"]}'
    assert label in first['body']
    assert ui_contains(label)
    stopped()
    assert played(invocation) == [7, 7]
    assert time.monotonic() - before >= 2 * catalog[6]['duration']
    passed('--alarm 7: suoneria fissa, nome/numero reali nel popup GNOME, nessuna sovrapposizione e stop dopo due melodie complete')

    run('--start', '--test-mode', '--alarm=0', '--count=3', '--interval=1')
    invocation = prop('InvocationID')
    until(lambda: (s := snapshot()) and s['alarm_requested'] == 0 and '(casuale)' in s['body'])
    stopped(20)
    selected = played(invocation)
    assert len(selected) == 3 and all(1 <= number <= 84 for number in selected)
    assert all(a != b for a, b in zip(selected, selected[1:]))
    passed(f'--alarm=0: tre riproduzioni casuali senza ripetizioni consecutive ({selected}), poi arresto automatico')

    # The full audible show verifies every installed file through the real desktop player.
    before = time.monotonic()
    run('--demo', '--test-mode', '--message=Show delle 84 suonerie')
    assert time.monotonic() - before < 1
    invocation, pid = prop('InvocationID'), prop('MainPID')
    state = until(lambda: (s := snapshot()) and s['mode'] == 'demo' and s)
    assert state['count'] == 84 and state['alarm'] == 1
    assert ui_contains('Suoneria 1/84 · Buongiorno')
    run('--demo', '--test-mode')
    run('--start', '--test-mode', '--count=9', '--alarm=20')
    assert prop('MainPID') == pid
    assert snapshot()['mode'] == 'demo' and snapshot()['count'] == 84
    seen = []
    paused = False
    deadline = time.monotonic() + 450
    while prop('ActiveState') == 'active':
        assert time.monotonic() < deadline
        state = snapshot()
        if state and state['alarm'] and (not seen or seen[-1] != state['alarm']):
            seen.append(state['alarm'])
            print(f'DEMO: {state["alarm"]:02d}/84 · {state["alarm_name"]}', flush=True)
        if state and state['completed'] >= 2 and not paused:
            run('--snooze=1')
            until(lambda: (s := snapshot()) and s['paused'])
            paused = True
        time.sleep(.1)
    stopped()
    assert seen == list(range(1, 85)), seen
    assert played(invocation) == list(range(1, 85))
    assert ui_contains('Show delle 84 suonerie') is False
    assert 'Notifica chiusa:' in '\n'.join(logs(invocation))
    passed('--demo completo: 1..84 in ordine, popup aggiornato, pausa/ripresa, istanza unica e chiusura automatica dopo la ottantaquattresima')

    assert 'Suoneria 20/84' in run('--test', '--alarm=20')
    passed('--test --alarm=20: riproduzione singola della suoneria richiesta')
finally:
    run('--stop')
Path('TEST-ALARMS-RESULTS.txt').write_text('\n'.join(results) + '\n')
