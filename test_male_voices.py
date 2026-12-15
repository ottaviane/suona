"""Comparable, red-marked samples of the two new male models."""
import os
os.environ['SUONA_LANG']='it'
import hashlib,json,subprocess,time,wave
from pathlib import Path
from voice_catalog import VOICES,vocal_path

EXE=str(Path.home()/'.local/bin/suona')
STATE=Path('/run/user')/str(__import__('os').getuid())/'suona'
if (STATE/'status.json').exists() and not json.loads((STATE/'status.json').read_text()).get('test_mode'):
 raise SystemExit('Notifica operativa attiva: rimandare il collaudo, servizio preservato.')
for command in ('--help','--catalog'):
 text=subprocess.check_output([EXE,command],text=True)
 for voice in ('GIORGIO','RICCARDO'):assert voice in text
baseline={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('vocals').glob('*.wav')}
assert len(baseline)==7
for name,digest in baseline.items():
 assert hashlib.sha256((Path.home()/'.local/share/suona/vocals'/name).read_bytes()).hexdigest()==digest
for voice in ('GIORGIO','RICCARDO'):
 for theme in ('SUCCESS','ERROR','WARNING','ALARM','INFO','QUESTION','WAIT'):
  with wave.open(str(vocal_path(theme,voice))) as wav:
   assert wav.getframerate()==48000 and wav.getnchannels()==1 and wav.getnframes()>24000
message="TEST CODEX. Confronto delle voci maschili. L'operazione è stata completata. È necessaria una conferma per proseguire."
wave_hashes=[]
for voice in ('GIORGIO','RICCARDO'):
 subprocess.run([EXE,'--start','--test-mode','--theme=INFO.1','--count=1','--vocal','--speak-message',f'--voce={voice.lower()}',f'--message={message}'],check=True)
 observed=False;deadline=time.monotonic()+35
 try:
  while time.monotonic()<deadline:
   if (STATE/'status.json').exists():
    s=json.loads((STATE/'status.json').read_text())
    assert s['voice']==voice and s['test_mode'] and s['vocal'] and s['speak_message']
    assert 'Voce '+voice in s['body']
    if not observed:wave_hashes.append(hashlib.sha256((STATE/'spoken-message.wav').read_bytes()).hexdigest())
    observed=True
   active=subprocess.check_output(['systemctl','--user','show','suona.service','-p','ActiveState','--value'],text=True).strip()
   if active=='inactive':break
   time.sleep(.1)
  else:raise AssertionError('Mancato arresto automatico')
  assert observed and not STATE.exists()
  assert subprocess.check_output(['systemctl','--user','show','suona.service','-p','Result','--value'],text=True).strip()=='success'
 finally:subprocess.run([EXE,'--stop'],check=True)
 print('PASS:',voice,'frase tematica e testo di confronto riprodotti; popup e arresto completo',flush=True)
assert len(set(wave_hashes))==2
Path('TEST-MALE-VOICES-RESULTS.txt').write_text('PASS: Giorgio e Riccardo registrati in help/catalogo; 14 frasi aggiuntive in PCM mono 48k; Paola invariata; testo di confronto identico sintetizzato con due modelli distinti, audio reale tematico e personalizzato, popup rosso e arresto automatico. La qualità percepita richiede valutazione all’ascolto.\n')
