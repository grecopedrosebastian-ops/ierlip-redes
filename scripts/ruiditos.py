"""Juegos de efectos para las placas animadas, sintetizados acá (sin temas de derechos). Uso: python scripts/ruiditos.py
Deja assets/sfx/kits/<juego>/{pop,ding,swish,cambio,trazo,tecleo}.mp3. El juego "clasico" son los de assets/sfx/."""
import os, subprocess
import numpy as np
SR = 44100; R = np.random.default_rng(7)
T = lambda d: np.arange(int(SR * d)) / SR
def tono(d, f, cae=20, arm=(1,), f2=None, ata=.002):
    t = T(d); w = 2 * np.pi * np.cumsum(np.linspace(f, f2 or f, len(t))) / SR
    return sum(a * np.sin(w * (k + 1)) for k, a in enumerate(arm)) * np.exp(-t * cae) * np.minimum(1, t / ata)
def ruido(d, lo, hi, env):
    n = int(SR * d); F = np.fft.rfft(R.normal(size=n)); q = np.fft.rfftfreq(n, 1 / SR); F *= np.exp(-((np.log2(np.maximum(q, 1)) - np.log2((lo * hi) ** .5)) / (np.log2(hi / lo) / 2)) ** 2)
    y = np.fft.irfft(F, n); return y / np.abs(y).max() * env(np.linspace(0, 1, n))
def junta(d, *ps):
    x = np.zeros(int(SR * d))
    for t, y in ps: i = int(t * SR); y = y[:len(x) - i]; x[i:i + len(y)] += y
    return x
arco = lambda u: np.sin(np.pi * u) ** 2; cae = lambda u: np.exp(-7 * u) * np.minimum(1, u * 60)
def teclas(f): return junta(1.6, *[(t, f(i) * (.6 + .4 * R.random())) for i, t in enumerate(np.cumsum(R.uniform(.07, .15, 13)) - .05)])
def rasca(lo, hi): return junta(1.6, *[(i * .2, ruido(.2, lo, hi, arco) * .8) for i in range(6)])
K = {
 "madera": dict(pop=tono(.18, 820, 38, (1, .3)), ding=junta(.7, (0, tono(.25, 660, 22, (1, .4))), (.11, tono(.5, 990, 12, (1, .4)))),
   swish=ruido(.35, 300, 1500, arco), cambio=junta(.35, (0, tono(.2, 220, 30, (1, .5))), (0, ruido(.08, 800, 3000, cae) * .5)), trazo=rasca(700, 2500), tecleo=teclas(lambda i: tono(.09, 560 + 90 * (i % 3), 60, (1, .3)))),
 "digital": dict(pop=tono(.14, 520, 26, (1, .15), 1040), ding=junta(.8, *[(i * .08, tono(.55, f, 8, (1, .2, .08)) * .7) for i, f in enumerate((784, 988, 1319))]),
   swish=tono(.32, 300, 7, (1, .1), 1500, .08) * .5 + ruido(.32, 1500, 6000, arco) * .4, cambio=junta(.3, (0, tono(.12, 880, 24, (1,), 440)), (.1, tono(.16, 660, 20, (1,), 990))),
   trazo=junta(1.6, *[(i * .1, tono(.09, 420 + 38 * i, 26) * .5) for i in range(12)]), tecleo=teclas(lambda i: tono(.05, 1200 + 200 * (i % 2), 70) * .7)),
 "burbuja": dict(pop=tono(.16, 260, 20, (1, .1), 900, .01), ding=junta(1.0, (0, tono(.9, 1175, 5, (1, .0, .25, .1)) * .7), (.13, tono(.8, 1760, 6, (1, .0, .2)) * .5)),
   swish=ruido(.45, 200, 900, arco), cambio=junta(.4, (0, tono(.14, 700, 16, (1,), 240, .01)), (.12, tono(.16, 300, 16, (1,), 800, .01))),
   trazo=junta(1.6, *[(i * .13, tono(.12, 300 + 60 * (i % 4), 20, (1,), 620 + 60 * (i % 4), .01) * .55) for i in range(9)]), tecleo=teclas(lambda i: tono(.07, 380, 36, (1,), 760, .005))),
}
if __name__ == "__main__":
    for k, s in K.items():
        os.makedirs(f"assets/sfx/kits/{k}", exist_ok=True)
        for n, y in s.items():
            y = np.concatenate([y * np.minimum(1, np.arange(len(y))[::-1] / 400), np.zeros(800)]); y = y / np.abs(y).max() * .7
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "128k", f"assets/sfx/kits/{k}/{n}.mp3"], input=(y * 32767).astype(np.int16).tobytes(), check=True)
