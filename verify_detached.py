#!/usr/bin/env python3
"""One-shot persistence audit, launched by systemd independently of Codex."""
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys

expected_invocation = sys.argv[1]

def prop(name):
    return subprocess.check_output(['systemctl', '--user', 'show', 'suona.service', '-p', name, '--value'], text=True).strip()

state, invocation, pid = prop('ActiveState'), prop('InvocationID'), prop('MainPID')
rows = subprocess.check_output(['journalctl', '--user', f'_SYSTEMD_INVOCATION_ID={expected_invocation}', '-o', 'json', '--no-pager'], text=True)
signals = [int(row['MESSAGE'].split('=')[1]) for line in rows.splitlines()
           if (row := json.loads(line)).get('MESSAGE', '').startswith('Segnale: uptime_cs=')]
if state == 'active' and invocation == expected_invocation and len(signals) >= 3:
    result = 'PASS: stesso servizio ancora attivo; segnali periodici registrati dopo la chiusura del chiamante.'
else:
    result = 'NON CONFERMATO: servizio arrestato, riavviato o sospeso nel frattempo; vedere stato e journal.'
report = '\n'.join([
    datetime.now().astimezone().isoformat(), result,
    f'ActiveState={state}; MainPID={pid}; InvocationID={invocation}',
    f'Invocazione attesa={expected_invocation}; segnali registrati={len(signals)}',
    'Intervalli osservati (s): ' + ', '.join(f'{(b-a)/100:.2f}' for a, b in zip(signals, signals[1:])),
    'Verifica eseguita autonomamente da systemd; non dipende da un tool Codex aperto.',
]) + '\n'
Path(__file__).with_name('VERIFICA-PERSISTENZA.txt').write_text(report)
print(report, end='')
