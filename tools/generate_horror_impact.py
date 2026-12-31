"""Synthesize an original, short, non-musical horror impact sound."""
import math
import random
import struct
import wave
from pathlib import Path

rate = 44100
rng = random.Random(612)
samples = []
low = 0.0
for i in range(int(rate * .42)):
    t = i / rate
    noise = rng.uniform(-1, 1)
    low += .045 * (noise - low)
    attack = min(1.0, t / .008)
    thump = math.sin(2 * math.pi * (68 * t + 23 * .035 * (1 - math.exp(-t / .035))))
    value = attack * (0.55 * thump * math.exp(-t / .075)
                      + 0.42 * low * math.exp(-t / .13)
                      + 0.12 * noise * math.exp(-t / .022))
    samples.append(value)
peak = max(abs(x) for x in samples)
path = Path(__file__).resolve().parents[1] / "assets/sounds/horror_impact.wav"
with wave.open(str(path), "wb") as out:
    out.setparams((1, 2, rate, 0, "NONE", "not compressed"))
    out.writeframes(b"".join(struct.pack("<h", int(x / peak * 14000)) for x in samples))
