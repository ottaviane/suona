"""Offline localization coverage, formatting, CLI languages and voice defaults."""
import ast
import json
import os
from pathlib import Path
import re
from string import Formatter
import subprocess
import tempfile
from unittest.mock import patch

from i18n import catalog, language, melody_name, tr
from voice_catalog import default_voice, VOICES
from generate_vocals import PHRASES

ROOT=Path(__file__).resolve().parent

def fields(text):
    return {field for _,field,_,_ in Formatter().parse(text) if field is not None}

def main():
    catalogs={code:catalog(code) for code in ('en','fr')}
    assert set(catalogs['en'])==set(catalogs['fr'])
    for code,data in catalogs.items():
        for key,value in data.items():
            assert value and fields(key)==fields(value),(code,key)
            assert re.findall(r'%[sd]',key)==re.findall(r'%[sd]',value),(code,key)
    # Every explicitly translated source string must have both translations.
    keys=set(PHRASES.values())
    for path in ROOT.glob('*.py'):
        if path.name.startswith('test_'):continue
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='tr' and node.args and isinstance(node.args[0],ast.Constant):
                keys.add(node.args[0].value)
    keys.update(re.findall(r"(?:fail|say|translate) '([^']*)'",(ROOT/'suona').read_text()))
    for code,data in catalogs.items():assert keys<=set(data),(code,keys-set(data))
    for code,voice,heading,empty in [('it','PAOLA','Uso','Nessun messaggio'),('en','LESSAC','Usage','No messages'),('fr','SIWIS','Utilisation','Aucun message')]:
        with patch.dict(os.environ,{'SUONA_LANG':code}):
            assert language()==code and default_voice()==voice
            assert VOICES[voice].get('language','it')==code
            if code!='it':assert 'variazione' not in melody_name('Successo — variazione 12')
            output=subprocess.check_output([str(ROOT/'suona'),'--help'],text=True)
            assert heading in output and voice in output
            for flag in ('--lang','--history','--speak-message','--snooze','--test-mode','--alarm','--theme','--count','--interval','--voce','--version'):assert flag in output,(code,flag)
            error=subprocess.run([str(ROOT/'suona'),'--history=101'],capture_output=True,text=True)
            assert error.returncode==1 and '100' in error.stderr
            with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'XDG_STATE_HOME':tmp}):
                output=subprocess.check_output([str(ROOT/'suona'),'--history'],text=True)
                assert empty in output
            selected=subprocess.check_output([str(ROOT/'suona'),'--lang=fr','--help'],text=True)
            assert 'Utilisation' in selected
    for args in [('--lang=de','--help'),('--lang',''),('--lang',),('--lang=en','--lang=fr')]:
        assert subprocess.run([str(ROOT/'suona'),*args],capture_output=True).returncode==1
    for value,expected in [('fr_FR.UTF-8','fr'),('en_US.UTF-8','en'),('it_IT.UTF-8','it'),('C.UTF-8','it'),('de_DE.UTF-8','it')]:
        with patch.dict(os.environ,{'LANG':value},clear=True):assert language()==expected
    print('PASS: tre lingue, copertura traduzioni, placeholder, help/CLI, storico e voci predefinite')

if __name__=='__main__':main()
