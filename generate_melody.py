#!/usr/bin/env python3
"""Generate an original, gentle major-key desktop chime using only stdlib."""
from array import array
import math
from pathlib import Path
import sys
import wave

RATE = 48000
DURATION = 3.8
notes = [(72, .32), (76, .32), (79, .42), (81, .32),
         (79, .32), (76, .32), (79, .40), (84, .65)]
samples = [0.0] * round(RATE * DURATION)
onset = 0.0
for midi, duration in notes:
    frequency = 440 * 2 ** ((midi - 69) / 12)
    tail = min(duration + .40, DURATION - onset)
    for i in range(round(tail * RATE)):
        t = i / RATE
        attack = min(1.0, t / .012)
        release = min(1.0, max(0.0, (tail - t) / .16))
        envelope = attack * math.exp(-3.1 * t) * release
        tone = (math.sin(2 * math.pi * frequency * t)
                + .22 * math.sin(2 * math.pi * frequency * 2 * t)
                + .07 * math.sin(2 * math.pi * frequency * 3 * t))
        index = round(onset * RATE) + i
        if index < len(samples):
            samples[index] += .35 * envelope * tone
    onset += duration
# A quiet C major harmony supports the bright melodic phrase.
for i in range(len(samples)):
    t = i / RATE
    envelope = min(1.0, t / .15) * min(1.0, (DURATION - t) / .65)
    for midi in (48, 55, 64):
        frequency = 440 * 2 ** ((midi - 69) / 12)
        samples[i] += .025 * envelope * math.sin(2 * math.pi * frequency * t)
peak = max(abs(value) for value in samples)
pcm = array('h', (round(value / peak * .60 * 32767) for value in samples))
if sys.byteorder != 'little':
    pcm.byteswap()
output = Path(__file__).with_name('positive-melody.wav')
with wave.open(str(output), 'wb') as sound:
    sound.setnchannels(1)
    sound.setsampwidth(2)
    sound.setframerate(RATE)
    sound.writeframes(pcm.tobytes())
print(f'{output}: {DURATION:.1f} s, PCM 16-bit, {RATE} Hz')
