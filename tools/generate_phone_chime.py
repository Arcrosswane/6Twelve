"""Create the short original, two-note SafeHome notification chime."""

import math
import os
import struct
import wave


def write_phone_chime(path: str = "assets/sounds/phone_notification.wav"):
    sample_rate = 48000
    duration = 0.56
    frames = int(sample_rate * duration)
    samples = []
    for i in range(frames):
        t = i / sample_rate
        if 0.015 <= t < 0.19:
            freq, start, length = 880.0, 0.015, 0.15
        elif 0.24 <= t < 0.48:
            freq, start, length = 1174.66, 0.24, 0.20
        else:
            samples.append(0)
            continue
        local = t - start
        env = min(1.0, local / 0.012) * max(0.0, 1.0 - local / length)
        value = int(6200 * env * math.sin(2.0 * math.pi * freq * local))
        samples.append(value)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)
        audio.writeframes(b"".join(struct.pack("<h", s) for s in samples))


if __name__ == "__main__":
    write_phone_chime()
