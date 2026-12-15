"""Genera assets/scream.wav: un urlo sintetico lungo 2.4s, in loop perfetto.
Sale (inspirazione = ingrandimento) per 1.2s e scende per 1.2s, come la
pulsazione dell'orologio in alarm_ring_screen.dart (1200ms, reverse)."""
import numpy as np, wave
sr = 44100; T = 2.4
t = np.arange(int(sr * T)) / sr
tri = 1 - np.abs(2 * t / T - 1)            # 0 -> 1 -> 0
s = tri * tri * (3 - 2 * tri)              # ~ Curves.easeInOut
rng = np.random.default_rng(7)
f0 = 380 + 1100 * s ** 1.3                 # pitch: da basso a stridulo
f0 *= 1 + 0.035 * np.sin(2 * np.pi * 7.5 * t) * (0.3 + s)   # vibrato isterico
f0 *= 1 + 0.012 * np.convolve(rng.standard_normal(len(t)), np.ones(800) / 800, 'same') * 8
ph = 2 * np.pi * np.cumsum(f0) / sr
x = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 30) if k * f0.max() < sr / 2.2)
noise = rng.standard_normal(len(t))
noise = np.convolve(noise, [1, -0.95], 'same')             # rumore acuto (raucedine)
x = x / np.abs(x).max() + noise * (0.15 + 0.35 * s)
amp = 0.12 + 0.88 * s ** 0.7
x = np.tanh(3.0 * x * amp) * amp           # distorsione = urlo graffiato
x = np.convolve(x, np.ones(3) / 3, 'same')
x *= 0.9 / np.abs(x).max()
pcm = (x * 32767).astype('<i2')
with wave.open('assets/scream.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
print(len(t) / sr, 's', pcm.size * 2 // 1024, 'KB')
