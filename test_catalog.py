"""Catalog and indexed-theme regression checks; no demo show is launched."""
import os
os.environ['SUONA_LANG']='it'
import hashlib,json,subprocess,time
from pathlib import Path
from alarms import load_library,selection_ids,choose_alarm
from theme_profiles import THEMES
exe=str(Path.home()/'.local/bin/suona')
lib=load_library()
assert len(lib)==84
hashes=set()
for theme in THEMES:
    ids=selection_ids(lib,theme=theme)
    assert len(ids)==12
    previous=None
    for _ in range(40):
        alarm=choose_alarm(lib,theme=theme,previous=previous)
        assert alarm.id in ids and alarm.id!=previous
        previous=alarm.id
    for index,number in enumerate(ids,1):
        assert choose_alarm(lib,theme=f'{theme}.{index}').id==number
        hashes.add(hashlib.sha256(lib[number].path.read_bytes()).hexdigest())
assert len(hashes)==84
catalog=subprocess.check_output([exe,'--catalog'],text=True)
for theme in THEMES:
    for index in range(1,13):assert f'{theme}.{index}' in catalog
for value in ('ERROR.0','ERROR.13','ERROR.x','ERROR.1.2','BOGUS.1'):
    assert subprocess.run([exe,'--start','--test-mode',f'--theme={value}'],capture_output=True).returncode!=0
for value in ('ERROR.3','SUCCESS.12'):
    subprocess.run([exe,'--test',f'--theme={value}'],check=True)
subprocess.run([exe,'--start','--test-mode','--theme=ERROR.3','--count=2','--interval=1'],check=True)
state=Path('/run/user')/str(__import__('os').getuid())/'suona'
try:
    observed=[]
    deadline=time.monotonic()+15
    while time.monotonic()<deadline:
        if (state/'status.json').exists():
            snapshot=json.loads((state/'status.json').read_text())
            assert snapshot['theme']=='ERROR' and snapshot['theme_index']==3
            assert snapshot['alarm']==selection_ids(lib,theme='ERROR')[2]
            assert '[ERROR.3]' in snapshot['body']
            observed.append(snapshot['alarm'])
        status=subprocess.check_output(['systemctl','--user','show','suona.service','-p','ActiveState','--value'],text=True).strip()
        if status=='inactive':break
        time.sleep(.1)
    else:raise AssertionError('mancato arresto automatico')
    assert observed and len(set(observed))==1
    assert not state.exists()
finally:
    subprocess.run([exe,'--stop'],check=True)
Path('TEST-CATALOG-RESULTS.txt').write_text('PASS: 84 WAV distinti, 12 per tema, tutti gli indici stabili, scelta casuale confinata al tema, catalogo completo, input non validi rifiutati.\nPASS: audio reale ERROR.3 e SUCCESS.12; servizio ERROR.3 fisso, indice nel popup/status e arresto automatico dopo due riproduzioni.\n')
print('PASS: catalogo, selezione casuale/indicizzata, audio e arresto automatico')
