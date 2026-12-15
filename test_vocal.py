import os
os.environ['SUONA_LANG']='it'
import json,subprocess,tempfile,time,wave
from pathlib import Path
from alarms import load_library,with_vocal,vocal_duration
lib=load_library();exe=str(Path.home()/'.local/bin/suona')
for theme in {a.theme for a in lib.values()}:
 alarm=next(a for a in lib.values() if a.theme==theme)
 with tempfile.TemporaryDirectory() as tmp:
  sequence=with_vocal(alarm,Path(tmp)/'sequence.wav')
  assert abs(sequence.duration-alarm.duration-vocal_duration(alarm))<.001
  with wave.open(str(alarm.path)) as a,wave.open(str(sequence.path)) as b:
   assert b.readframes(a.getnframes())==a.readframes(a.getnframes())
   assert b.readframes(12000)==bytes(24000)
   assert any(b.readframes(b.getnframes()))
subprocess.run([exe,'--start','--test-mode','--theme=ERROR.3','--vocal','--count=1'],check=True)
start=time.monotonic();state=Path('/run/user')/str(__import__('os').getuid())/'suona'
seen=False
try:
 while time.monotonic()-start<15:
  if (state/'status.json').exists():
   s=json.loads((state/'status.json').read_text());assert s['vocal'] and s['theme']=='ERROR';seen=True
  status=subprocess.check_output(['systemctl','--user','show','suona.service','-p','ActiveState','--value'],text=True).strip()
  if status=='inactive':break
  time.sleep(.1)
 else:raise AssertionError('Arresto non avvenuto')
 assert seen and time.monotonic()-start>=lib[18].duration+vocal_duration(lib[18])-.2
 assert not state.exists()
finally:subprocess.run([exe,'--stop'],check=True)
Path('TEST-VOCAL-RESULTS.txt').write_text('PASS: sette frasi italiane locali, melodia poi pausa poi voce; durata/ETA comprensiva della voce, servizio ERROR.3 e arresto dopo la sequenza completa, cleanup runtime.\n')
print('PASS: sequenze vocali e arresto completo')
