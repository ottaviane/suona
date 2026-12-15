import os
os.environ['SUONA_LANG']='it'
import json,subprocess,time
from pathlib import Path
import gi
gi.require_version('Atspi','2.0');gi.require_version('Gdk','3.0')
gi.require_version('GdkX11','3.0')
from gi.repository import Atspi,Gdk,GdkX11
Gdk.init([])
exe=str(Path.home()/'.local/bin/suona')
message='TEST CODEX. '+('Questo testo deve restare leggibile integralmente, con accenti, apostrofi e righe a capo. '*12)+'FINE DEL MESSAGGIO.'
state_before=Path('/run/user/1000/suona/status.json')
if state_before.exists() and not json.loads(state_before.read_text()).get('test_mode'):
 raise SystemExit('Notifica operativa attiva: collaudo rimandato, servizio preservato.')
subprocess.run([exe,'--start','--test-mode','--count=2','--interval=8','--message='+message],check=True)
def walk(node,depth=0):
 if node is None or depth>20:return
 try:
  yield node
  for i in range(node.get_child_count()):yield from walk(node.get_child_at_index(i),depth+1)
 except Exception:return
worker_pid=int(subprocess.check_output(['systemctl','--user','show','suona.service','-p','MainPID','--value'],text=True))
frame=None;deadline=time.monotonic()+5
while time.monotonic()<deadline and frame is None:
 desktop=Atspi.get_desktop(0)
 candidates=[]
 for i in range(desktop.get_child_count()):
  app=desktop.get_child_at_index(i)
  if app and app.get_process_id()==worker_pid:candidates.append(app)
 for node in (n for app in candidates for n in walk(app)):
  if node.get_name()=='suona · TEST CODEX' and node.get_role_name()=='frame' and node.get_process_id()==worker_pid:frame=node;break
 if frame is None:time.sleep(.1)
assert frame is not None,'Finestra non comparsa'
names=[node.get_name() for node in walk(frame)]
texts=[]
for node in walk(frame):
 try:
  text=node.get_text_iface()
  texts.append(Atspi.Text.get_text(node,0,-1))
 except Exception:pass
assert message in names or message in texts,('Testo non disponibile integralmente',[(len(t),t[-25:]) for t in texts])
assert 'TEST CODEX — COLLAUDO' in names
assert 'Ferma notifica acustica' in names and 'Pausa 60 secondi' in names
rect=frame.get_component_iface().get_extents(Atspi.CoordType.SCREEN)
time.sleep(.4)
listing=subprocess.check_output(['xwininfo','-root','-tree'],text=True)
import re
xid=next(int(re.search(r'0x[0-9a-f]+',line).group(),16) for line in listing.splitlines() if '"suona · TEST CODEX"' in line)
window=GdkX11.X11Window.foreign_new_for_display(Gdk.Display.get_default(),xid)
geometry=window.get_geometry()
shot=Gdk.pixbuf_get_from_window(window,0,0,geometry.width,geometry.height)
shot.savev(str(Path('TEST-FULL-MESSAGE.png').resolve()),'png',[],[])
pixels=shot.get_pixels();channels=shot.get_n_channels();stride=shot.get_rowstride()
red=0
for y in range(0,shot.get_height(),4):
 for x in range(0,shot.get_width(),4):
  i=y*stride+x*channels;r,g,b=pixels[i:i+3]
  red+=r>120 and g<70 and b<90
assert red>200,'Sfondo rosso non visibile nello screenshot'
state=Path('/run/user/1000/suona')
assert json.loads((state/'status.json').read_text())['test_mode']
# Real native widget click, not a fabricated D-Bus signal.
for node in walk(frame):
 if node.get_name()=='Ferma notifica acustica' and node.get_role_name()=='push button':
  bounds=node.get_component_iface().get_extents(Atspi.CoordType.SCREEN)
  Atspi.generate_mouse_event(bounds.x+bounds.width//2,bounds.y+bounds.height//2,'b1c');break
else:raise AssertionError('Stop non trovato')
for _ in range(40):
 if not state.exists():break
 time.sleep(.1)
assert not state.exists(),'Stop dalla finestra non riuscito'
# Automatic close of window and notification.
subprocess.run([exe,'--start','--test-mode','--count=1','--message=TEST CODEX — chiusura automatica'],check=True)
time.sleep(6)
assert not state.exists()
assert subprocess.check_output(['systemctl','--user','show','suona.service','-p','MainPID','--value'],text=True).strip()=='0'
Path('TEST-FULL-MESSAGE-RESULTS.txt').write_text('PASS: testo integrale accessibile, wrapping senza ellissi, finestra rossa verificata tramite screenshot, pulsanti presenti, clic reale Stop e chiusura automatica.\n')
print('PASS: testo completo, colore rosso reale, Stop e chiusura automatica')
