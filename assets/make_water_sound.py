import math
import random
import struct
import wave
from pathlib import Path

out = Path(__file__).resolve().parent / "water.wav"

sr = 44100
duration = 1.1
n = int(sr * duration)

lp = 0.0
with wave.open(str(out), "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(sr)

    frames = bytearray()
    for i in range(n):
        t = i / sr

        # Fast fade in/out for subtle cue
        if t < 0.12:
            env = t / 0.12
        elif t > duration - 0.22:
            env = max(0.0, (duration - t) / 0.22)
        else:
            env = 1.0

        w = random.uniform(-1.0, 1.0)
        lp = 0.997 * lp + 0.003 * w

        # Very quiet, soft texture
        y = math.tanh(lp * 0.8) * 0.045 * env

        s = int(max(-1.0, min(1.0, y)) * 32767)
        frames.extend(struct.pack('<h', s))

    wf.writeframes(frames)

print(out)
