#!/usr/bin/env python3
"""Real GNOME notification checks, including actual mouse clicks via AT-SPI."""
import os
os.environ['SUONA_LANG']='it'
import json
from pathlib import Path
import subprocess
import tempfile
import time

import gi
gi.require_version('Atspi', '2.0')
from gi.repository import Atspi

EXE = str(Path.home() / '.local/bin/suona')
STATE = Path('/run/user') / str(__import__('os').getuid()) / 'suona'
DEFAULT = 'utility suona in esecuzione'
results = []

def run(*args, expected=0):
    p = subprocess.run([EXE, *args], capture_output=True, text=True, timeout=7)
    assert p.returncode == expected, (args, p.stdout, p.stderr)
    return p.stdout

def prop(name):
    return subprocess.check_output(['systemctl', '--user', 'show', 'suona.service', '-p', name, '--value'], text=True).strip()

def snapshot():
    try:
        return json.loads((STATE / 'status.json').read_text())
    except FileNotFoundError:
        return None

def until(predicate, seconds=5):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        value = predicate()
        if value:
            return value
        time.sleep(.1)
    raise AssertionError('Condizione non soddisfatta entro il tempo previsto')

def stopped():
    until(lambda: prop('ActiveState') == 'inactive', 15)
    assert prop('Result') == 'success'
    assert prop('MainPID') == '0'
    assert not STATE.exists()

def nodes(node, depth=0):
    if depth > 18:
        return
    try:
        yield node
        for i in range(node.get_child_count()):
            yield from nodes(node.get_child_at_index(i), depth + 1)
    except Exception:
        return

def ui_nodes():
    desktop = Atspi.get_desktop(0)
    for i in range(desktop.get_child_count()):
        app = desktop.get_child_at_index(i)
        if app.get_name() == 'gnome-shell':
            return nodes(app)
    raise AssertionError('Interfaccia GNOME non accessibile')

def ui_names():
    result = []
    for node in ui_nodes():
        try:
            result.append(node.get_name())
        except Exception:
            pass  # GNOME replaces accessible nodes when the live text updates.
    return result

def click(label):
    deadline = time.monotonic() + 4
    while time.monotonic() < deadline:
        for node in ui_nodes():
            try:
                if node.get_name() == label and node.get_role_name() == 'push button':
                    rect = node.get_component_iface().get_extents(Atspi.CoordType.SCREEN)
                    if rect.width > 0 and rect.height > 0 and rect.x >= 0 and rect.y >= 0:
                        assert Atspi.generate_mouse_event(rect.x + rect.width // 2, rect.y + rect.height // 2, 'b1c')
                        return
                    # GNOME reveals banner actions on hover; respect normal urgency/DND.
                    banner = node
                    for _ in range(3):
                        banner = banner.get_parent()
                    bounds = banner.get_component_iface().get_extents(Atspi.CoordType.SCREEN)
                    if bounds.x >= 0 and bounds.width > 0:
                        Atspi.generate_mouse_event(bounds.x + bounds.width // 2, bounds.y + 35, 'abs')
            except Exception:
                continue
        time.sleep(.1)
    raise AssertionError(f'Pulsante non visibile: {label}; non viene simulato alcun segnale D-Bus')

def passed(message):
    results.append(message)
    print('PASS:', message, flush=True)

sentinel = subprocess.Popen(['sleep', '180'])
try:
    run('--stop')
    for args in [('--start', '--message'), ('--start', '--message='),
                 ('--status', '--message=test'), ('--start', '--message=a', '--message=b')]:
        run(*args, expected=1)
    passed('validazione di --message: valore obbligatorio, non vuoto, unico e solo con --start')

    title = 'Collaudo suona: conto alla rovescia'
    with tempfile.TemporaryFile(mode='w+') as capture:
        monitor = subprocess.Popen(['dbus-monitor', '--session', "interface='org.freedesktop.Notifications'"],
                                   stdout=capture, stderr=subprocess.DEVNULL)
        try:
            run('--start', '--test-mode', '--count=2', '--interval=5', f'--message={title}')
            first = until(lambda: (s := snapshot()) and s['message'] == title and s)
            assert first['remaining'] == 2 and 8 <= first['seconds_remaining'] <= 9, first
            notification_id = until(lambda: (STATE / 'notification').exists() and (STATE / 'notification').read_text())
            names = ui_names()
            assert any(title in name for name in names), names
            assert any('Tema INFO · Suoneria' in name for name in names)
            assert any('Chiusura totale tra:' in name and 'Riproduzioni rimanenti: 2 di 2' in name for name in names)
            until(lambda: (s := snapshot()) and s['remaining'] == 1 and s, 7)
            later = snapshot()
            assert later['seconds_remaining'] < first['seconds_remaining']
            assert (STATE / 'notification').read_text() == notification_id
            names = ui_names()
            assert any('Riproduzioni rimanenti: 1 di 2' in name for name in names)
            stopped()
            assert not any(title in name for name in ui_names()), 'notifica ancora presente dopo l’arresto automatico'
            time.sleep(.2)
        finally:
            monitor.terminate()
            monitor.wait(timeout=2)
        capture.seek(0)
        bus_log = capture.read()
        assert bus_log.count('member=CloseNotification') >= 2, 'CloseNotification non inoltrato al desktop GNOME'
        assert 'member=NotificationClosed' in bus_log
    passed('popup GNOME: messaggio personalizzato, secondi e count aggiornati, stesso ID, scomparsa a fine count e chiusura D-Bus inoltrata')

    # Both syntaxes preserve quotes, punctuation and shell metacharacters literally.
    literal = 'Lavoro pronto: "ciao"; l’utility \\ $HOME $(nessun-comando)'
    for args in [(f'--message={literal}',), ('--message', literal)]:
        run('--start', '--test-mode', '--count=1', *args)
        state = until(lambda: (s := snapshot()) and s['message'] == literal and s)
        assert state['remaining'] == 1
        stopped()
    passed('--message=TESTO e --message TESTO conservano letteralmente spazi, virgolette e metacaratteri')

    run('--start', '--test-mode', '--count=2', '--interval=5')
    until(lambda: (STATE / 'notification').exists())
    assert snapshot()['message'] == DEFAULT
    click('Pausa 60 secondi')
    paused = until(lambda: (s := snapshot()) and s['paused'] and s)
    assert paused['seconds_remaining'] >= 60
    pid = prop('MainPID')
    notification_id = (STATE / 'notification').read_text()
    run('--start', '--test-mode', '--count=9', '--message=Non sostituire')
    assert prop('MainPID') == pid
    assert snapshot()['message'] == DEFAULT
    assert snapshot()['count'] == 2
    assert (STATE / 'notification').read_text() == notification_id
    until(lambda: (s := snapshot()) and s['remaining'] == 1, 6)
    run('--snooze=1')
    resumed = until(lambda: (s := snapshot()) and not s['paused'] and s, 3)
    assert resumed['remaining'] == 1 and resumed['seconds_remaining'] <= 5
    stopped()
    passed('clic reale su Pausa 60 secondi: ETA aggiornato, conteggio preservato, avvio idempotente e ripresa con chiusura automatica')

    run('--start', '--test-mode', '--count=4')
    until(lambda: (STATE / 'notification').exists())
    assert snapshot()['message'] == DEFAULT
    assert 60 <= snapshot()['seconds_remaining'] <= 64
    click('Ferma notifica acustica')
    stopped()
    assert not any(DEFAULT in name for name in ui_names())
    assert sentinel.poll() is None
    passed('clic reale su Ferma notifica acustica: chiusura del popup e del solo servizio suona; processo estraneo preservato')

    run('--start', '--test-mode')
    state = until(lambda: (s := snapshot()) and s)
    assert state['remaining'] is None and state['seconds_remaining'] is None
    assert 'illimitate' in state['body']
    run('--stop')
    stopped()
    passed('senza count: durata illimitata esplicita e popup rimosso con --stop')
finally:
    run('--stop')
    sentinel.terminate()
    sentinel.wait()
Path('TEST-NOTIFICATIONS-RESULTS.txt').write_text('\n'.join(results) + '\n')
