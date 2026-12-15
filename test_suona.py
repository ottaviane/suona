#!/usr/bin/env python3
"""Integration tests against the installed desktop service (brief audible signals)."""
import os
os.environ['SUONA_LANG']='it'
import concurrent.futures
import json
from pathlib import Path
import subprocess
import time

SUONA = str(Path.home() / '.local/bin/suona')
STATE = Path('/run/user') / str(__import__('os').getuid()) / 'suona'

def run(*args, expected=0):
    p = subprocess.run([SUONA, *args], capture_output=True, text=True, timeout=7)
    assert p.returncode == expected, (args, p.returncode, p.stdout, p.stderr)
    return p.stdout

def prop(name):
    return subprocess.check_output(['systemctl', '--user', 'show', 'suona.service', '-p', name, '--value'], text=True).strip()

def signals(invocation):
    data = subprocess.check_output(['journalctl', '--user', f'_SYSTEMD_INVOCATION_ID={invocation}', '-o', 'json', '--no-pager'], text=True)
    return [int(row['MESSAGE'].split('=')[1]) for line in data.splitlines()
            if (row := json.loads(line)).get('MESSAGE', '').startswith('Segnale: uptime_cs=')]

results = []
def passed(message):
    results.append(message)
    print('PASS:', message, flush=True)

sentinel = subprocess.Popen(['sleep', '120'])
try:
    run('--stop')
    run('--status', expected=3)
    assert not STATE.exists()
    run('--help')
    run('--test')
    for args in [('--start', '--interval=0'), ('--start', '--interval=-1'),
                 ('--start', '--interval=1;touch /tmp/not-executed'),
                 ('--stop', '--start'), ('--interval=20',), ('--snooze=0',),
                 ('--start', '--interval=99999999999999999'), ('--_worker',)]:
        run(*args, expected=1)
    run('--snooze=60', expected=1)
    passed('help, audio reale, stato inattivo, argomenti non validi e snooze da inattivo')

    before = time.monotonic()
    # This caller exits completely; the next checks run from another process.
    subprocess.run([SUONA, '--start', '--test-mode', '--interval=5'], check=True, stdout=subprocess.DEVNULL, timeout=2)
    elapsed = time.monotonic() - before
    assert elapsed < 1, elapsed
    pid = prop('MainPID')
    invocation = prop('InvocationID')
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        outputs = list(pool.map(lambda _: run('--start', '--test-mode', '--interval=20'), range(8)))
    assert all('già attivo' in output for output in outputs)
    assert prop('MainPID') == pid
    assert 'intervallo=5 s' in run('--status')
    deadline = time.monotonic() + 16
    ticks = signals(invocation)
    while len(ticks) < 3 and time.monotonic() < deadline:
        time.sleep(0.2)
        ticks = signals(invocation)
    assert len(ticks) >= 3, ticks
    assert all(495 <= b-a <= 545 for a, b in zip(ticks, ticks[1:])), ticks
    parent = subprocess.check_output(['ps', '-o', 'ppid=', '-p', pid], text=True).strip()
    assert parent != str(__import__('os').getpid())
    assert 'app.slice/suona.service' in prop('ControlGroup')
    assert (STATE / 'notification').read_text().strip().isdigit()
    passed(f'avvio in {elapsed:.3f}s, chiamante terminato, PID unico con 8 avvii concorrenti, cadenza e notifica desktop')

    time.sleep(3.5)  # Let the 3.8-second melody finish before testing snooze.
    run('--snooze=2')
    assert 'snooze residuo=2 s' in run('--status')
    time.sleep(0.35)
    count = len(signals(invocation))
    time.sleep(0.8)
    assert len(signals(invocation)) == count
    time.sleep(1.3)
    assert len(signals(invocation)) > count
    assert 'snooze residuo=0 s' in run('--status')
    passed('snooze senza segnali durante la pausa e ripresa automatica alla scadenza')

    run('--stop')
    run('--stop')
    assert sentinel.poll() is None
    assert not STATE.exists()
    assert not Path('/proc', pid).exists()
    assert prop('MainPID') == '0'
    run('--status', expected=3)
    passed('stop idempotente, processo estraneo preservato, PID e runtime rimossi')

    run('--start', '--test-mode')
    assert 'intervallo=20 s' in run('--status')
    run('--snooze=60')
    assert 'snooze residuo=60 s' in run('--status')
    run('--start', '--test-mode')
    assert 'snooze residuo=60 s' in run('--status')
    run('--stop')
    run('--start', '--test-mode', '--interval=20')
    assert 'snooze residuo=0 s' in run('--status')
    run('--stop')
    passed('default e intervallo esplicito 20 s, snooze=60 rispettato da start, ripartenza pulita')
finally:
    run('--stop')
    sentinel.terminate()
    sentinel.wait()
Path('TEST-RESULTS.txt').write_text('\n'.join(results) + '\n')
