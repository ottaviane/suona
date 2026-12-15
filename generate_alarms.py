#!/usr/bin/env python3
"""Render twenty themed melodies and chords using only Python's standard library."""
from array import array
from i18n import tr, melody_name
import hashlib
import json
import math
from pathlib import Path
import shutil
import sys
import wave

from theme_profiles import ALARM_THEMES, CHORDS, MELODIES, NAMES, PROFILES

RATE = 48000
# Name, BPM, MIDI pitches, note lengths in beats, rests after notes in beats.
SCORES = [
    ('Buongiorno', 120, [72,76,79,81,79,76,79,84], [.64,.64,.84,.64,.64,.64,.8,1.3], [0,0,0,0,0,0,0,0]),
    ('Saltelli', 132, [72,74,76,79,76,74,72], [.5,.5,1,.5,.5,1,1.5], [.25,0,.5,0,.25,0,0]),
    ('Raggio di sole', 108, [72,76,79,84], [1,1,1,2], [.25,.25,.5,0]),
    ('Girotondo', 144, [76,79,81,79,76,74,72,76], [.5,.75,.5,.75,1,.5,1,1], [0,.25,0,.25,0,.5,0,0]),
    ('Sorriso', 112, [79,76,74,76,72], [1,.75,.75,1,1.5], [.25,0,.5,.25,0]),
    ('Piccola festa', 156, [72,76,79,72,76,79,81,83,84,79], [.5,.5,.75,.5,.5,.75,.5,.5,1,1], [0,0,.25,0,0,.25,0,.25,.25,0]),
    ('Arcobaleno', 124, [72,74,76,77,79,81,84], [.5,.5,.75,.5,.75,1,1.5], [0,.25,0,.25,.25,.25,0]),
    ('Campanelline', 138, [84,79,76,79,84,81], [.5,1,.5,1,1,1.5], [.5,0,.25,0,.5,0]),
    ('Passeggiata', 104, [72,76,74,77,76,79], [.75,.75,1,.5,1,1.5], [.25,0,.25,.25,.25,0]),
    ('Balzelli', 148, [79,72,79,76,81,77,84,79,84], [.5,.5,.75,.5,.75,.5,.75,1,1], [.25,0,.25,0,.25,0,.25,.25,0]),
    ('Serenita', 100, [76,79,77,76,72], [1,1,.75,.75,1.5], [.25,.25,0,.25,0]),
    ('Scintille', 160, [72,79,76,84,79,81,77,83,79,84], [.5,.5,.5,1,.5,.75,.5,.75,.75,1], [0,.25,0,.25,0,.25,0,.25,0,0]),
    ('Valzerino', 126, [72,76,79,74,77,81,76,79,84], [1,.5,.5,1,.5,.5,1,.5,1], [.25,0,0,.25,0,0,.25,0,0]),
    ('Buone notizie', 116, [79,81,79,76,84,79], [.75,.75,1,.5,1.5,1], [.25,0,.25,.5,.25,0]),
    ('Gocce allegre', 142, [76,72,77,74,79,76,84,79], [.5,.75,.5,.75,.5,1,.75,1.5], [.25,.25,0,.25,0,.25,0,0]),
    ('Salto di gioia', 128, [72,79,84,81,79], [.75,1,1,.75,1.5], [.5,.25,.25,.25,0]),
    ('Fischiettando', 134, [79,76,79,81,79,74,76,72], [.75,.5,.75,1,.5,.75,.75,1], [0,.25,.25,0,.25,0,.25,0]),
    ('Mattino', 106, [72,74,76,79,84,76], [.75,.5,.75,1,1,1.5], [.25,.25,0,.25,.25,0]),
    ('Coriandoli', 152, [84,81,79,76,79,77,74,76,79,84], [.5,.5,.75,.5,.75,.5,.5,.75,.75,1], [.25,0,.25,0,.25,0,.25,0,.25,0]),
    ('Gran sorriso', 118, [72,76,77,79,84,79,84], [.75,.5,.75,.75,1,.5,1.5], [.25,0,.25,0,.25,.25,0]),
]


# Additional scores vary contour, register, articulation and rests deterministically.
from theme_profiles import BASE_IDS
for theme, profile in PROFILES.items():
    for local, number in enumerate(profile['alarms'], 1):
        if number <= 20:
            continue
        base = BASE_IDS[theme][(local - 1) % len(BASE_IDS[theme])]
        _, bpm, original, _, _ = SCORES[base - 1]
        pitches = list(MELODIES.get(base, original))
        count = 4 + local % 7
        pitches = [pitches[(j + local) % len(pitches)] for j in range(count)]
        if theme == 'ERROR':
            pitches = sorted(pitches, reverse=True)
            pitches[-1] = 69
        elif theme in ('SUCCESS', 'QUESTION'):
            pitches = sorted(pitches)
        if local % 3 == 0:
            pitches[0] += 12
        beats = [.5 + ((j * 3 + local) % 5) * .25 for j in range(count)]
        rests = [.25 if (j + local) % 3 == 0 else 0 for j in range(count)]
        rests[-1] = 0
        MELODIES[number] = pitches
        NAMES[number] = f"{profile['label']} — variazione {local}"
        SCORES.append((NAMES[number], bpm + local * 2, pitches, beats, rests))

def add_tone(samples, midi, onset, duration, profile, gain=1.0):
    frequency = 440 * 2 ** ((midi - 69) / 12)
    offset = round(onset * RATE)
    for i in range(min(round(duration * RATE), len(samples) - offset)):
        t = i / RATE
        envelope = min(1.0, t / profile['attack']) * min(1.0, (duration - t) / .055)
        envelope *= profile['sustain'] + (1 - profile['sustain']) * math.exp(-profile['decay'] * t)
        if profile['tremolo']:
            envelope *= .70 + .30 * math.cos(2 * math.pi * profile['tremolo'] * t)
        phase = 2 * math.pi * frequency * t
        if profile['vibrato']:
            phase += profile['vibrato'] * frequency / 5 * math.sin(2 * math.pi * 5 * t)
        tone = sum(amplitude * math.sin(harmonic * phase) for harmonic, amplitude in profile['partials'])
        samples[offset + i] += gain * envelope * tone


def accompaniment(profile, target):
    style = profile['chord_style']
    if style in ('fast_pulse', 'slow_pulse', 'pluck'):
        step, length = {'fast_pulse': (.38, .20), 'slow_pulse': (.65, .36), 'pluck': (.50, .26)}[style]
        onsets = [i * step for i in range(math.ceil((target - .20) / step))]
        lengths = [min(length, target - onset - .05) for onset in onsets]
    elif style == 'double':
        onsets = [0, .28, target * .52, target * .52 + .28]
        lengths = [.20, .34, .20, min(.65, target - onsets[-1] - .05)]
    else:
        step = target / len(profile['chords'])
        onsets = [i * step for i in range(len(profile['chords']))]
        lengths = [min(step + .04, target - onset - .05) for onset in onsets]
    result = []
    for index, (onset, duration) in enumerate(zip(onsets, lengths)):
        chord = profile['chords'][index % len(profile['chords'])]
        voices = []
        for voice, midi in enumerate(CHORDS[chord]):
            delay = voice * .035 if style == 'strum' else 0
            voices.append({'midi': midi, 'onset': round(onset + delay, 6),
                           'duration': round(max(.04, duration - delay), 6)})
        result.append({'chord': chord, 'voices': voices})
    return result


def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    catalog = []
    for number, (name, bpm, pitches, beats, rests) in enumerate(SCORES, 1):
        theme = ALARM_THEMES[number]
        profile = PROFILES[theme]
        name = NAMES.get(number, name)
        pitches = [pitch + profile['transpose'] for pitch in MELODIES.get(number, pitches)]
        assert 4 <= len(pitches) <= 10
        assert len(pitches) == len(beats) == len(rests)
        assert all(pitch % 12 in {0, 2, 4, 5, 7, 9, 11} for pitch in pitches)
        beat = 60 / bpm
        natural = sum(beats) * beat + sum(rests) * beat + .30
        target = 3.8 if number == 1 else max(3.2, min(4.5, natural))
        stretch = (target - .30) / (natural - .30)
        events, onset = [], 0.0
        for pitch, length, rest in zip(pitches, beats, rests):
            duration, pause = length * beat * stretch, rest * beat * stretch
            events.append({'midi': pitch, 'onset': round(onset, 6),
                           'duration': round(duration, 6), 'pause': round(pause, 6)})
            onset += duration + pause
        samples = [0.0] * round(target * RATE)
        for index, event in enumerate(events):
            duration = event['duration'] + (.25 if index == len(events) - 1 else 0)
            add_tone(samples, event['midi'], event['onset'], duration, profile,
                     gain=(1.0, .90, .95)[index % 3])
        chords = accompaniment(profile, target)
        pad = {'partials': [(1, 1), (2, .06), (3, .025)], 'attack': .035,
               'decay': 2.5 if profile['chord_style'] in ('pluck', 'double') else 1.0,
               'sustain': .25, 'tremolo': 0, 'vibrato': 0}
        for chord in chords:
            gain = profile['chord_gain'] / math.sqrt(len(chord['voices']))
            for voice in chord['voices']:
                add_tone(samples, voice['midi'], voice['onset'], voice['duration'], pad, gain)
        peak = max(abs(value) for value in samples)
        pcm = array('h', (round(value / peak * .55 * 32767) for value in samples))
        if sys.byteorder != 'little':
            pcm.byteswap()
        filename = f'alarm-{number:02d}.wav'
        output = destination / filename
        with wave.open(str(output), 'wb') as sound:
            sound.setnchannels(1)
            sound.setsampwidth(2)
            sound.setframerate(RATE)
            sound.writeframes(pcm.tobytes())
        catalog.append({'id': number, 'name': name, 'file': filename,
                        'duration': target, 'bpm': round(bpm / stretch, 2),
                        'notes': events, 'theme': theme, 'timbre': profile['timbre'],
                        'accompaniment': chords, 'synthesis': profile, 'sha256': hashlib.sha256(output.read_bytes()).hexdigest()})
        print(tr('{number:2}: {name:18} {count:2} note, {duration:.2f} s · {theme} · {timbre}', number=number,name=melody_name(name),count=len(events),duration=target,theme=theme,timbre=tr(profile['timbre'])))
    assert len({(tuple(event['midi'] for event in item['notes']), tuple(event['duration'] for event in item['notes'])) for item in catalog}) == len(SCORES)
    assert len({item['sha256'] for item in catalog}) == len(SCORES)
    (destination / 'manifest.json').write_text(json.dumps(
        {'scale': 'Note della scala di Do maggiore', 'sample_rate': RATE, 'themes': PROFILES, 'alarms': catalog}, indent=2, ensure_ascii=False) + '\n')
    # Compatibility for the original single sound path and existing integrations.
    shutil.copyfile(destination / 'alarm-01.wav', destination.parent / 'positive-melody.wav')


if __name__ == '__main__':
    generate(Path(__file__).with_name('alarms'))
