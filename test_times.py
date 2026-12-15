#!/usr/bin/env python3
"""Real desktop integration checks for finite melodies; leaves service stopped."""
import os
os.environ['SUONA_LANG']='it'
import json
from pathlib import Path
import subprocess
import time
import wave

SUONA = str(Path.home() / '.local/bin/suona')
STATE = Path('/run/user') / str(__import__('os').getuid()) / 'suona'
CONFIG = Path.home() / '.config/suona'
with wave.open(str(Path.home() / '.local/share/suona/positive-melody.wav')) as sound:
    DURATION = sound.getnframes() / sound.getframerate()

def run(*args, expected=0):
    p = subprocess.run([SUONA, *args], capture_output=True, text=True, timeout=7)
    assert p.returncode == expected, (args, p.stdout, p.stderr)
    return p.stdout

def prop(name):
    return subprocess.check_output(['systemctl', '--user', 'show', 'suona.service', '-p', name, '--value'], text=True).strip()

def messages(invocation):
    rows = subprocess.check_output(['journalctl', '--user', f'_SYSTEMD_INVOCATION_ID={invocation}', '-o', 'json', '--no-pager'], text=True)
    return [json.loads(row).get('MESSAGE', '') for row in rows.splitlines()]

def wait_stopped(deadline):
    while prop('ActiveState') != 'inactive':
        assert time.monotonic() < deadline, 'servizio non arrestato entro il limite'
        time.sleep(.1)
    assert prop('Result') == 'success'
    assert prop('MainPID') == '0'
    assert not STATE.exists()

def check_log(invocation, count):
    logs = messages(invocation)
    assert sum(line.startswith('Segnale:') for line in logs) == count, logs
    assert f'Arresto automatico dopo {count} segnali.' in logs, logs
    assert not any('riproduzione audio fallita' in line for line in logs), logs

results = []
def passed(message):
    print('PASS:', message, flush=True)
    results.append(message)

try:
    run('--stop')
    for args in [('--start', '--count=0'), ('--start', '--count=-1'),
                 ('--start', '--count=abc'), ('--start', '--count=1000000'),
                 ('--start', '--count'), ('--start', '--times'),
                 ('--start', '--count='), ('--start', '--count', '--stop'),
                 ('--start', '--times=1', '--count=1'), ('--count=2',),
                 ('--status', '--count=2')]:
        run(*args, expected=1)
    passed('limiti non validi, valori mancanti, duplicati e uso senza --start rifiutati')

    for args in [('--count=1',), ('--count', '1'), ('--times=1',), ('--times', '1')]:
        before = time.monotonic()
        run('--start', '--test-mode', '--alarm=1', *args)
        invocation = prop('InvocationID')
        assert time.monotonic() - before < 1
        wait_stopped(before + 8)
        assert time.monotonic() - before >= DURATION - .15
        check_log(invocation, 1)
        run('--status', expected=3)
        passed(f'{" ".join(args)}: un segnale completo, avvio immediato e arresto automatico pulito')

    before = time.monotonic()
    run('--start', '--test-mode', '--alarm=1', '--count=2', '--interval=5')
    invocation = prop('InvocationID')
    pid = prop('MainPID')
    # Pause after the first complete melody, before the next scheduled signal.
    time.sleep(DURATION + .3)
    run('--snooze=2')
    deadline_file = (STATE / 'snooze').read_text()
    run('--start', '--test-mode', '--count=9', '--interval=20')
    assert prop('MainPID') == pid
    assert (CONFIG / 'count').read_text().strip() == '2'
    assert (CONFIG / 'interval').read_text().strip() == '5'
    assert (STATE / 'snooze').read_text() == deadline_file
    time.sleep(.5)
    assert sum(line.startswith('Segnale:') for line in messages(invocation)) == 1
    wait_stopped(before + 16)
    check_log(invocation, 2)
    assert time.monotonic() - before >= DURATION * 2 + 2
    passed('due melodie complete, snooze, stesso PID/limite su start ripetuto e cleanup automatico')
finally:
    run('--stop')
Path('TEST-TIMES-RESULTS.txt').write_text('\n'.join(results) + '\n')
