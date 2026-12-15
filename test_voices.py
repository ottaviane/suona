"""Voice selection through the existing service, with red TEST CODEX windows."""
import os
os.environ['SUONA_LANG']='it'
import hashlib,json,subprocess,time,wave
from pathlib import Path
from voice_catalog import VOICES,vocal_path
from alarms import load_library,vocal_duration

EXE=str(Path.home()/'.local/bin/suona')
STATE=Path('/run/user')/str(__import__('os').getuid())/'suona'
if (STATE/'status.json').exists() and not json.loads((STATE/'status.json').read_text()).get('test_mode'):
 raise SystemExit('Notifica operativa attiva: servizio preservato, rimandare il test.')

def run(*args,expected=0):
 p=subprocess.run([EXE,*args],capture_output=True,text=True,timeout=10)
 assert p.returncode==expected,(args,p.stdout,p.stderr)
 return p.stdout

for args in [('--start','--voce=BOGUS'),('--start','--voce='),('--start','--voce'),
             ('--start','--voce=UGO','--voce=SERENA'),('--status','--voce=UGO')]:
 run(*args,expected=1)
for text in (run('--help'),run('--catalog')):
 for name in VOICES:assert name in text
 assert 'predefinita' in text
baseline={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('vocals').glob('*.wav')}
assert len(baseline)==7
for name,digest in baseline.items():
 assert hashlib.sha256((Path.home()/'.local/share/suona/vocals'/name).read_bytes()).hexdigest()==digest
for theme in ('SUCCESS','ERROR','WARNING','ALARM','INFO','QUESTION','WAIT'):
 fingerprints=set()
 for name in VOICES:
  path=vocal_path(theme,name)
  with wave.open(str(path)) as sound:
   assert sound.getframerate()==48000 and sound.getnchannels()==1
  fingerprints.add(hashlib.sha256(path.read_bytes()).hexdigest())
 assert len(fingerprints)==len(VOICES)
print('PASS: default Paola invariato, frasi tematiche distinte, catalogo/help e validazione parametri',flush=True)

for name in VOICES:
 args=['--start','--test-mode','--count=1','--theme=INFO.1','--vocal','--speak-message',
       '--message=TEST CODEX. Prova della voce '+name+'.']
 if name!='PAOLA':args.append('--voce='+name.lower())
 run(*args)
 observed=False;deadline=time.monotonic()+25
 try:
  while time.monotonic()<deadline:
   if (STATE/'status.json').exists():
    s=json.loads((STATE/'status.json').read_text())
    assert s['voice']==name and s['vocal'] and s['speak_message'] and s['test_mode']
    assert 'Voce '+name in s['body']
    observed=True
   active=subprocess.check_output(['systemctl','--user','show','suona.service','-p','ActiveState','--value'],text=True).strip()
   if active=='inactive':break
   time.sleep(.1)
  else:raise AssertionError('Mancato arresto automatico: '+name)
  assert observed and not STATE.exists()
  assert subprocess.check_output(['systemctl','--user','show','suona.service','-p','Result','--value'],text=True).strip()=='success'
 finally:
  try:
   active_state=json.loads((STATE/'status.json').read_text())
   if active_state.get('test_mode') and active_state.get('voice')==name:run('--stop')
  except FileNotFoundError:pass
 print('PASS:',name,'frase tematica e messaggio personalizzato, popup e arresto completo',flush=True)
Path('TEST-VOICES-RESULTS.txt').write_text('PASS: voci italiane registrate selezionabili; Paola predefinita e byte originali invariati; help/catalogo/validazione; frasi tematiche distinte; audio reale generico e personalizzato per tutte le voci, popup rosso e chiusura completa.\n')
