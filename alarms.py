#!/usr/bin/env python3
"""Shared catalog for suona's existing service and one-shot audio test."""
from dataclasses import dataclass, replace
import json
import math
from pathlib import Path
from i18n import tr, melody_name
import random
import shutil
import subprocess
import wave
import tempfile

from voice_catalog import DEFAULT_VOICE, VOICES, normalize_voice, print_voices, vocal_path

from theme_profiles import ALARM_THEMES, DEFAULT_THEME, PROFILES, THEMES

DATA = Path.home() / '.local/share/suona/alarms'
RANDOM = random.SystemRandom()


@dataclass(frozen=True)
class Alarm:
    id: int
    name: str
    path: Path
    duration: float
    theme: str
    timbre: str


def load_library(directory=DATA):
    manifest = json.loads((directory / 'manifest.json').read_text())
    library = {}
    for item in manifest['alarms']:
        number = item['id']
        path = directory / item['file']
        if not isinstance(number, int) or number in library or path.parent != directory:
            raise ValueError(tr('catalogo suonerie non valido'))
        with wave.open(str(path)) as sound:
            duration = sound.getnframes() / sound.getframerate()
        if item['theme'] != ALARM_THEMES[number]:
            raise ValueError(tr('tema della suoneria non valido'))
        library[number] = Alarm(number, melody_name(item['name']), path, duration, item['theme'], tr(item['timbre']))
    if set(library) != set(ALARM_THEMES):
        raise ValueError(tr('il catalogo deve contenere le suonerie del catalogo completo'))
    return library


def selection_ids(library, number=None, theme=DEFAULT_THEME):
    theme, _, index = theme.upper().partition('.')
    if theme not in THEMES:
        raise ValueError(f'tema non valido: {theme}')
    if number is not None:
        return [number] if number else list(sorted(library))
    candidates = [key for key, alarm in sorted(library.items()) if alarm.theme == theme]
    if index:
        if not index.isdigit() or not 1 <= int(index) <= len(candidates):
            raise ValueError(tr('indice del tema: 1..12'))
        return [candidates[int(index) - 1]]
    return candidates


def choose_alarm(library, number=None, previous=None, theme=DEFAULT_THEME):
    candidates = selection_ids(library, number, theme)
    if number:
        return library[candidates[0]]
    return library[RANDOM.choice([key for key in candidates if key != previous] or candidates)]


def demo_ids(library, theme=None):
    return list(sorted(library)) if theme is None else selection_ids(library, theme=theme)


def play_command(player, alarm):
    return ['timeout', str(math.ceil(alarm.duration + 2)), player, str(alarm.path)]


def speech_paths(alarm, speech_path=None, include_theme=True, voice=DEFAULT_VOICE):
    return ([vocal_path(alarm.theme, voice)] if include_theme else []) + ([Path(speech_path)] if speech_path else [])


def vocal_duration(alarm, speech_path=None, include_theme=True, voice=DEFAULT_VOICE):
    duration = 0
    for path in speech_paths(alarm, speech_path, include_theme, voice):
        with wave.open(str(path)) as speech:
            duration += .25 + speech.getnframes() / speech.getframerate()
    return duration


def with_vocal(alarm, destination, speech_path=None, include_theme=True, voice=DEFAULT_VOICE):
    with wave.open(str(alarm.path)) as melody:
        frames = melody.readframes(melody.getnframes())
    for path in speech_paths(alarm, speech_path, include_theme, voice):
        with wave.open(str(path)) as speech:
            assert speech.getnchannels() == 1 and speech.getsampwidth() == 2 and speech.getframerate() == 48000
            frames += bytes(24000) + speech.readframes(speech.getnframes())
    with wave.open(str(destination), 'wb') as output:
        output.setnchannels(1); output.setsampwidth(2); output.setframerate(48000)
        output.writeframes(frames)
    return replace(alarm, path=Path(destination), duration=len(frames) / 96000)


def test_alarm(number=None, theme=DEFAULT_THEME, vocal=False, speak_message=False, message=None, voice=DEFAULT_VOICE):
    alarm = choose_alarm(load_library(), number, theme=theme)
    print(tr('Tema {_0} · Suoneria {_1}/84 · {_2} · {_3}', _0=alarm.theme, _1=alarm.id, _2=alarm.name, _3=alarm.timbre), flush=True)
    if vocal or speak_message:
        with tempfile.TemporaryDirectory(prefix='suona-vocal-') as temporary:
            speech_path = None
            if speak_message:
                from speech import prepare_message
                speech_path = prepare_message(message, Path(temporary)/'message.wav', voice)
            combined = with_vocal(alarm, Path(temporary) / 'sequence.wav', speech_path, vocal, voice)
            return play_once(combined)
    return play_once(alarm)


def play_once(alarm):
    for name in ('paplay', 'pw-play'):
        if player := shutil.which(name):
            if subprocess.run(play_command(player, alarm)).returncode == 0:
                return 0
    print(tr('suona: riproduzione audio fallita'), flush=True)
    return 1


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument('--test', action='store_true')
    command.add_argument('--demo-count', action='store_true')
    command.add_argument('--catalog', action='store_true')
    parser.add_argument('--alarm', type=int, choices=range(85))
    parser.add_argument('--theme', type=str.upper, default=DEFAULT_THEME)
    parser.add_argument('--vocal', action='store_true')
    parser.add_argument('--speak-message', action='store_true')
    parser.add_argument('--message')
    parser.add_argument('--voce',type=str.upper,choices=VOICES,default=DEFAULT_VOICE)
    args = parser.parse_args()
    if args.catalog:
        print_voices()
        library = load_library()
        for theme in THEMES:
            print(f'\n{theme} — {tr(PROFILES[theme]["timbre"])}')
            for index, number in enumerate(selection_ids(library, theme=theme), 1):
                alarm = library[number]
                print(f'  {theme}.{index:<2}  --alarm={number:<2}  {alarm.name}  ({alarm.duration:.2f} s)')
    elif args.demo_count:
        print(len(demo_ids(load_library(), args.theme)))
    else:
        raise SystemExit(test_alarm(args.alarm, args.theme, args.vocal, args.speak_message, args.message, args.voce))
