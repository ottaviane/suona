"""Download external ONNX/config files without replacing existing models."""
from concurrent.futures import ThreadPoolExecutor
import json
from i18n import tr
from pathlib import Path
import urllib.request

ROOT=Path(__file__).with_name('voice-models')
DOWNLOADS={
 'LESSAC':('rhasspy/piper-voices','en/en_US/lessac/medium/en_US-lessac-medium.onnx','en_US-lessac-medium.onnx'),
 'SIWIS':('rhasspy/piper-voices','fr/fr_FR/siwis/medium/fr_FR-siwis-medium.onnx','fr_FR-siwis-medium.onnx'),
 'PAOLA':('rhasspy/piper-voices','it/it_IT/paola/medium/it_IT-paola-medium.onnx','it_IT-paola-medium.onnx'),
 'SERENA':('rhasspy/piper-voices','it/it_IT/serena/high/it_IT-serena-high.onnx','it_IT-serena-high.onnx'),
 'UGO':('Einrich99/PiperTTS-UGO-Italian','medium/it_IT-ugo-medium.onnx','it_IT-ugo-medium.onnx'),
 'MIRO':('Phoonnx/pipertts_it-IT_miro','miro_it-IT.onnx','it_IT-miro-medium.onnx'),
 'GIORGIO':('ruslanmv/hp-piper-voices','it/it_IT/giorgio/high/it_IT-giorgio-high.onnx','it_IT-giorgio-high.onnx'),
 'DII':('Phoonnx/pipertts_it-IT_dii','dii_it-IT.onnx','it_IT-dii-medium.onnx'),
 'RICCARDO':('rhasspy/piper-voices','it/it_IT/riccardo/x_low/it_IT-riccardo-x_low.onnx','it_IT-riccardo-x_low.onnx'),
}

def download(item):
 name,spec=item
 repo,remote,local=spec[:3]
 configuration=spec[3] if len(spec)>3 else remote+'.json'
 record=ROOT/f'{name}-source.json'
 if record.exists():revision=json.loads(record.read_text())['revision']
 else:revision=json.load(urllib.request.urlopen('https://huggingface.co/api/models/'+repo,timeout=30))['sha']
 for suffix in ('','.json'):
  target=ROOT/(local+suffix)
  if target.exists():continue
  request=urllib.request.Request(f'https://huggingface.co/{repo}/resolve/{revision}/{remote if not suffix else configuration}',headers={'User-Agent':'suona-local-voices'})
  temporary=target.with_name(target.name+'.download')
  try:
   with urllib.request.urlopen(request,timeout=120) as source,temporary.open('wb') as output:
    while chunk:=source.read(1024*1024):output.write(chunk)
   temporary.replace(target)
  finally:
   temporary.unlink(missing_ok=True)
 (ROOT/f'{name}-source.json').write_text(json.dumps({'repository':repo,'revision':revision,'path':remote},indent=2))
 print(name,tr('scaricata'),flush=True)

if __name__=='__main__':
 ROOT.mkdir(exist_ok=True)
 with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(download,DOWNLOADS.items()))
