"""Pure profile/report checks; no notifications or audio launched."""
import os
os.environ['SUONA_LANG']='it'
import json,tempfile
from pathlib import Path
from unittest.mock import patch
from voice_catalog import VOICES
from voice_profiles import get_profile

configuration=json.loads(Path('voice-profiles.json').read_text())
profiles=configuration['profiles']
assert set(profiles)==set(VOICES)
assert profiles['PAOLA']=={}
assert set(configuration.get('approved_voices',[]))<=set(VOICES)
for name in VOICES:
 if name not in configuration['approved_voices']:
  assert profiles[name]=={}
  continue
 approved=json.loads(Path(f'approved-voices/{name}.json').read_text())
 assert approved['approved'] and approved['profile']==profiles[name]
 assert get_profile(name)==profiles[name]
with tempfile.TemporaryDirectory() as temporary,patch.object(Path,'home',return_value=Path(temporary)):
 directory=Path(temporary)/'.config/suona';directory.mkdir(parents=True)
 override=directory/'voice-profiles.json'
 override.write_text(json.dumps({'profiles':{'UGO':{'length_scale':1.1}}}))
 assert get_profile('UGO')['length_scale']==1.1
 for bad in ({'volume':4},{'noise_scale':-1},{'length_scale':0},{'pitch':9},{'normalize_audio':1}):
  override.write_text(json.dumps({'profiles':{'UGO':bad}}))
  try:get_profile('UGO')
  except ValueError:pass
  else:raise AssertionError(bad)
Path('TEST-VOICE-PROFILES-RESULTS.txt').write_text('PASS: sette profili approvati, Paola invariata; override per voce e validazione parametri.\n')
print('PASS: profili, A/B e validazione override')
