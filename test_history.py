"""History retention, concurrent writers, private storage and CLI validation."""
import os
os.environ['SUONA_LANG']='it'
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch

from message_history import append_message, directory, format_messages, latest

def write_message(number):
    append_message(f'concorrenza {number}', 'INFO')

def main():
    with tempfile.TemporaryDirectory() as temporary, patch.dict(os.environ, {'XDG_STATE_HOME':temporary}):
        assert latest()==[]
        assert format_messages(latest())=='Nessun messaggio nello storico.'
        for number in range(105):append_message(f'Messaggio {number}\nAccenti: è già così.', 'QUESTION')
        assert len(latest(100))==100
        assert latest()[0]['message'].startswith('Messaggio 104\n')
        assert latest()[1]['message'].startswith('Messaggio 103\n')
        assert latest(100)[-1]['message'].startswith('Messaggio 5\n')
        for count in (10,20,30,100):assert len(latest(count))==count
        assert directory().stat().st_mode & 0o777==0o700
        assert (directory()/'history.json').stat().st_mode & 0o777==0o600
        for count in (0,-1,101,True,'2'):
            try:latest(count)
            except ValueError:pass
            else:raise AssertionError(count)
        # Concurrent processes must not lose writes, even at the retention limit.
        with ProcessPoolExecutor(max_workers=4) as pool:list(pool.map(write_message,range(16)))
        assert len(latest(100))==100
        assert {r['message'] for r in latest(16)}=={f'concorrenza {i}' for i in range(16)}
        output=subprocess.check_output(['./suona','--history','10'],text=True)
        assert output.count('concorrenza ')==10
        for args in [('--history=0',),('--history=101',),('--history=x',),('--history=',),
                     ('--history','--start'),('--history','--count=2')]:
            assert subprocess.run(['./suona',*args],capture_output=True).returncode!=0
        path=directory()/'history.json'
        path.write_text('{corrotto')
        try:append_message('non sovrascrivere', 'INFO')
        except ValueError:pass
        else:raise AssertionError('Storico corrotto sovrascritto')
        assert path.read_text()=='{corrotto'
        path.unlink()
        outside=Path(temporary)/'outside';outside.write_text('privato')
        path.symlink_to(outside)
        try:append_message('non seguire link', 'INFO')
        except OSError:pass
        else:raise AssertionError('Link simbolico seguito')
        assert outside.read_text()=='privato'
    print('PASS: storico 2/10/20/30/100, limite, concorrenza, permessi, corruzione e link')

if __name__=='__main__':main()
