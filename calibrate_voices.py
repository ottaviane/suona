"""Measure comparable speech rates and prepare conservative per-voice profiles.
Produces WAV A/B samples and a numerical report; does not claim perceptual scoring.
"""
import json,math,re,shutil,subprocess,tempfile,wave
from pathlib import Path
from i18n import tr
from piper_tts import PiperVoice,SynthesisConfig
from voice_catalog import VOICES
from voice_profiles import synthesis_parameters,write_speech_wave

ROOT=Path(__file__).parent
TEXT="Codex. Progetto Suona. L'operazione è stata completata con successo. È necessaria la tua autorizzazione per proseguire. Attenzione, è stato riscontrato un errore."
TEXTS={'it':TEXT,
 'en':"Codex. Suona project. The operation has completed successfully. Your approval is required to continue. Warning, an error has occurred.",
 'fr':"Codex. Projet Suona. L’opération est terminée avec succès. Votre autorisation est nécessaire pour continuer. Attention, une erreur s’est produite."}
TARGETS={'RICCARDO':145,'MIRO':150,'UGO':150}
OUT=ROOT/'voice-calibration'
OUT.mkdir(exist_ok=True)
existing=json.loads((ROOT/'voice-profiles.json').read_text())
approved=existing.get('approved_voices',[])
profiles={};report=[]

def render(voice,path,params,text):
 with tempfile.TemporaryDirectory() as tmp:
  raw=Path(tmp)/'raw.wav'
  with wave.open(str(raw),'wb') as sound:
   voice.synthesize_wav(text,sound,syn_config=SynthesisConfig(**synthesis_parameters(params)) if synthesis_parameters(params) else None)
  write_speech_wave(raw,path,params)
 with wave.open(str(path)) as sound:duration=sound.getnframes()/sound.getframerate()
 return duration,60*len(re.findall(r"\b[\wÀ-ÿ]+(?:[’\x27][\wÀ-ÿ]+)?\b",text))/duration

for name,info in VOICES.items():
 text=TEXTS[info.get('language','it')]
 words=len(re.findall(r"\b[\wÀ-ÿ]+(?:[’\x27][\wÀ-ÿ]+)?\b",text))
 print(tr('TARATURA'),name,flush=True)
 model=ROOT/'voice-models'/info['file']
 original=json.loads(Path(str(model)+'.json').read_text()).get('inference',{})
 voice=PiperVoice.load(str(model))
 before=OUT/f'{name}-prima.wav';after=OUT/f'{name}-regolata.wav'
 duration,wpm=render(voice,before,{},text)
 if name=='PAOLA' or name in approved:
  parameters=existing['profiles'][name];target=None
  if parameters:new_duration,new_wpm=render(voice,after,parameters,text)
  else:shutil.copyfile(before,after);new_duration,new_wpm=duration,wpm
 else:
  target=TARGETS.get(name,155)
  parameters={'length_scale':round(max(.5,min(2,original.get('length_scale',1)*wpm/target)),3),
              'noise_scale':round(max(.40,min(.65,original.get('noise_scale',.667)*.9)),3),
              'noise_w_scale':round(max(.4,min(.75,original.get('noise_w',.8)*.85)),3),
              'sentence_silence':.16,'normalize_audio':True,'volume':.94}
  for attempt in range(3):
   new_duration,new_wpm=render(voice,after,parameters,text)
   if abs(new_wpm-target)<=8:break
   parameters['length_scale']=round(max(.5,min(2,parameters['length_scale']*new_wpm/target)),3)
  # Ensure the published profile exactly matches the last rendered sample.
  if abs(new_wpm-target)>8:new_duration,new_wpm=render(voice,after,parameters,text)
 profiles[name]=parameters
 report.append({'voice':name,'text':text,'words':words,'before_seconds':duration,'after_seconds':new_duration,
                'before_wpm':wpm,'after_wpm':new_wpm,'target_wpm':target,'parameters':parameters,
                'target_met':target is None or abs(new_wpm-target)<=12})
 print(tr('{voice}: {before:.1f} -> {after:.1f} parole/min',voice=name,before=wpm,after=new_wpm),flush=True)
(OUT/'proposed-profiles.json').write_text(json.dumps({'version':1,'profiles':profiles,'approved_voices':approved},indent=2)+'\n')
(OUT/'report.json').write_text(json.dumps({'texts':TEXTS,'results':report},indent=2,ensure_ascii=False)+'\n')
(OUT/'CONFRONTO.txt').write_text(tr('Confronto sulla stessa frase nella lingua di ogni voce. Prima: impostazioni modello; regolata: profilo proposto.')+'\n'+tr('Paola è il riferimento invariato. Velocità misurata sul file completo, pause incluse; non è una valutazione percettiva.')+'\n\n'+ '\n'.join(f'{r["voice"]:9} {r["before_wpm"]:6.1f} -> {r["after_wpm"]:6.1f} parole/min' for r in report)+'\n')
