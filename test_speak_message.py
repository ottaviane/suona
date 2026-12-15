import os
os.environ['SUONA_LANG']='it'
import json,subprocess,time,tempfile,wave
from pathlib import Path
from alarms import load_library,with_vocal,vocal_duration
from speech import prepare_message
exe=str(Path.home()/'.local/bin/suona')
for args in [('--start','--speak-message'),('--status','--speak-message','--message=x'),('--start','--speak-message','--message=   '),('--start','--speak-message','--speak-message','--message=x')]:
 assert subprocess.run([exe,*args],capture_output=True).returncode!=0
with tempfile.TemporaryDirectory() as tmp:
 text="Codex. L'operazione richiede una risposta."
 speech=prepare_message(text,Path(tmp)/'message.wav')
 alarm=load_library()[18]
 for generic in (False,True):
  combined=with_vocal(alarm,Path(tmp)/f'{generic}.wav',speech,generic)
  assert abs(combined.duration-alarm.duration-vocal_duration(alarm,speech,generic))<.001
  with wave.open(str(alarm.path)) as a,wave.open(str(combined.path)) as b:
   assert b.readframes(a.getnframes())==a.readframes(a.getnframes())
subprocess.run([exe,'--start','--test-mode','--count=2','--interval=1','--theme=ERROR.3','--speak-message','--message=Codex. È richiesta una risposta.'],check=True)
state=Path('/run/user')/str(__import__('os').getuid())/'suona'
try:
 deadline=time.monotonic()+35; timestamps=set(); seen=False
 while time.monotonic()<deadline:
  if (state/'status.json').exists():
   s=json.loads((state/'status.json').read_text()); assert s['speak_message'] and s['vocal'];seen=True
   timestamps.add((state/'spoken-message.wav').stat().st_mtime_ns)
  active=subprocess.check_output(['systemctl','--user','show','suona.service','-p','ActiveState','--value'],text=True).strip()
  if active=='inactive':break
  time.sleep(.1)
 else:raise AssertionError('Mancato arresto dopo parlato')
 assert seen and len(timestamps)==1 and not state.exists()
finally:subprocess.run([exe,'--stop'],check=True)
Path('TEST-SPEAK-MESSAGE-RESULTS.txt').write_text('PASS: validazione opzioni; sintesi neurale locale del testo personalizzato; ordine melodia/parlato e composizione con --vocal; durata completa; sintesi una volta per avvio con riuso in due ripetizioni; cleanup e arresto automatico.\n')
print('PASS: messaggio personalizzato, riuso, conteggio e pulizia')
