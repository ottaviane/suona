"""Validated per-voice synthesis profiles, shared by fixed and free speech."""
import json,math
from pathlib import Path
from i18n import tr
from voice_catalog import normalize_voice

RANGES={'length_scale':(.5,2.0),'noise_scale':(0,1),'noise_w_scale':(0,1),
        'volume':(.1,1),'sentence_silence':(0,1)}

def get_profile(name):
    name=normalize_voice(name)
    source=Path(__file__).with_name('voice-profiles.json')
    if not source.exists():source=Path.home()/'.local/share/suona/voice-profiles.json'
    data=json.loads(source.read_text()) if source.exists() else {'profiles':{}}
    profile=dict(data.get('profiles',{}).get(name,{}))
    override=Path.home()/'.config/suona/voice-profiles.json'
    if override.exists():profile.update(json.loads(override.read_text()).get('profiles',{}).get(name,{}))
    for key,value in profile.items():
        if key=='postprocess':
            validate_postprocess(value)
        elif key=='normalize_audio':
            if not isinstance(value,bool):raise ValueError(tr('normalize_audio deve essere booleano'))
        elif key not in RANGES or isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or not RANGES[key][0]<=value<=RANGES[key][1]:
            raise ValueError(tr('Parametro vocale non valido: {_0}', _0=key))
    return profile

# Postprocessing is deliberately constrained to numeric controls, never shell text.
POST_RANGES={'highpass_hz':(20,150),'low_mid_hz':(100,500),'low_mid_gain_db':(-6,3),
 'low_mid_q':(.3,3),'denoise_db':(0,6),'denoise_floor_db':(-70,-20),
 'presence_hz':(1500,4500),'presence_gain_db':(-3,3),'presence_q':(.3,3)}

def validate_postprocess(profile):
 if not isinstance(profile,dict):raise ValueError(tr('postprocess deve essere un oggetto'))
 for key,value in profile.items():
  if key=='track_noise':
   if not isinstance(value,bool):raise ValueError(tr('track_noise deve essere booleano'))
  elif key not in POST_RANGES or isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or not POST_RANGES[key][0]<=value<=POST_RANGES[key][1]:
   raise ValueError(tr('Parametro timbrico non valido: {_0}', _0=key))

def synthesis_parameters(profile):
 return {key:value for key,value in profile.items() if key!='postprocess'}

def postprocess_filters(profile):
 p=profile.get('postprocess')
 if not p:return ''
 validate_postprocess(p)
 return (f"highpass=f={p.get('highpass_hz',65)},"
         f"equalizer=f={p.get('low_mid_hz',260)}:t=q:w={p.get('low_mid_q',.8)}:g={p.get('low_mid_gain_db',-2)},"
         f"afftdn=nr={p.get('denoise_db',3)}:nf={p.get('denoise_floor_db',-45)}:tn={int(p.get('track_noise',True))},"
         f"equalizer=f={p.get('presence_hz',2600)}:t=q:w={p.get('presence_q',.9)}:g={p.get('presence_gain_db',.8)}")

def write_speech_wave(raw,output,profile):
 import subprocess,shutil
 # Match the audition exactly: resample first, then apply filters at 48 kHz.
 base=Path(raw).with_name('resampled.wav')
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-ar','48000','-ac','1',str(base)],check=True)
 filters=postprocess_filters(profile)
 if filters:
  subprocess.run(['ffmpeg','-v','error','-y','-i',str(base),'-af',filters,'-ar','48000','-ac','1',str(output)],check=True)
 else:shutil.copyfile(base,output)
