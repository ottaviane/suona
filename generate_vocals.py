"""Generate local Italian neural speech with Piper, keeping runtime playback offline."""
from pathlib import Path
from i18n import tr
import subprocess,tempfile,wave
PHRASES = {
 'SUCCESS':'Operazione completata con successo.',
 'ERROR':'È stato riscontrato un errore.',
 'WARNING':'Attenzione. È necessaria una verifica.',
 'ALARM':'Allarme. È richiesto un intervento immediato.',
 'INFO':'È disponibile una nuova informazione.',
 'QUESTION':'È richiesta una tua risposta.',
 'WAIT':'Operazione in corso. Attendere, per favore.',
}
def generate(voice_name="PAOLA"):
 from voice_catalog import VOICES, normalize_voice
 voice_name=normalize_voice(voice_name)
 from piper_tts import PiperVoice,SynthesisConfig
 from voice_profiles import get_profile,synthesis_parameters,write_speech_wave
 parameters=get_profile(voice_name)
 from i18n import tr
 import os
 os.environ['SUONA_LANG']=VOICES[voice_name].get('language','it')
 synthesis=synthesis_parameters(parameters)
 config=SynthesisConfig(**synthesis) if synthesis else None
 model=Path(__file__).with_name('voice-models')/VOICES[voice_name]['file']
 voice=PiperVoice.load(str(model))
 output=Path(__file__).with_name('vocals')
 if voice_name!='PAOLA':output=output/voice_name
 output.mkdir(parents=True,exist_ok=True)
 for theme,text in PHRASES.items():
  text=tr(text)
  with tempfile.TemporaryDirectory() as tmp:
   raw=Path(tmp)/'speech.wav'
   with wave.open(str(raw),'wb') as audio:
    voice.synthesize_wav(text,audio,syn_config=config)
   write_speech_wave(raw,output/f'{theme}.wav',parameters)
  print(theme,text,flush=True)
if __name__=='__main__':
 import importlib.util,os,sys
 if importlib.util.find_spec('piper_tts') is None:
  python=Path(__file__).with_name('.venv-voice')/'bin/python'
  if not python.exists():raise SystemExit(tr('Installare piper-tts in .venv-voice prima di rigenerare le voci.'))
  os.execv(str(python),[str(python),str(Path(__file__).resolve()),*sys.argv[1:]])
 import argparse
 from voice_catalog import VOICES
 parser=argparse.ArgumentParser()
 parser.add_argument('--voce',type=str.upper,choices=VOICES,default='PAOLA')
 args=parser.parse_args()
 generate(args.voce)
