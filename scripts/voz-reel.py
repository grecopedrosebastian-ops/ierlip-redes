"""Voz en off para los reels explicados (templates/reel-personaje.html).

Uso:  python scripts/voz-reel.py reel.json carpeta_salida [voz=eleven | eleven:<voice_id> | es-AR-TomasNeural] [velocidad=+6%]
reel.json: la pieza del template ({"escenas": [{"tipo", "voz", ...}]}); también acepta [[inicio, duración, "texto"], ...].
Voz: "eleven" usa Franco de ElevenLabs (ELEVENLABS_API_KEY del entorno o de .env, que no se versiona);
cualquier otro nombre es una voz de edge-tts (gratis, sin clave), que sirve de respaldo.
Cada escena dura su base (DUR, igual que en el template) o lo que tarda la voz en decir su frase (+0,6 s), lo que sea
mayor: la voz va a ritmo natural y es el video el que se acomoda. Deja en la carpeta:
  voz.wav       la voz sola, ya ubicada en cada escena
  datos.json    la pieza + TIEMPOS ([[inicio, duración], ...]), total y pops (para la música); va a render-animada --datos
Después: scripts/audio-explicado.py arma la música con datos.json, y ffmpeg mezcla (ver paquete-diario.yml).
Requiere: pip install edge-tts numpy, y ffmpeg en el PATH.
"""
import asyncio, json, os, subprocess, sys, wave
import numpy as np
import edge_tts

SR = 44100
guion_f, carpeta = sys.argv[1:3]
VOZ = sys.argv[3] if len(sys.argv) > 3 else "eleven"
VEL = sys.argv[4] if len(sys.argv) > 4 else "+6%"
DUR = {"texto": 2.2, "barras": 0.5, "ticket": 5.5, "cifra": 3, "lista": 4.5, "cierre": 3.8}   # igual que en el template
pieza = json.load(open(guion_f, encoding="utf-8"))
if isinstance(pieza, dict):
    guion = [[0, e.get("dur") or DUR.get(e.get("tipo"), 3), e.get("voz", "")] for e in pieza["escenas"]]
else:
    guion, pieza = pieza, {}
os.makedirs(carpeta, exist_ok=True)

def leer(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768

FRANCO = "jbWMqMKDKL7X0v1DXTHH"
# Indicaciones de tono de eleven_v4 según la escena (no se leen en voz alta).
TONO = {"cierre": "[confident]", "ticket": "[curious]", "lista": "[curious]"}

def eleven(texto, path, tono):
    """ElevenLabs: voz = "eleven" (Franco) o "eleven:<voice_id>". La clave va en .env, nunca en el código."""
    import urllib.request
    clave = os.environ.get("ELEVENLABS_API_KEY")
    if not clave and os.path.exists(".env"):
        for linea in open(".env", encoding="utf-8"):
            k, _, v = linea.strip().partition("=")
            os.environ.setdefault(k, v.strip().strip('"'))
        clave = os.environ.get("ELEVENLABS_API_KEY")
    voz_id = VOZ.partition(":")[2] or FRANCO
    if not clave:
        sys.exit("Falta ELEVENLABS_API_KEY en .env")
    cuerpo = json.dumps({"text": f"{tono} {texto}", "model_id": "eleven_v4",
                         "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voz_id}?output_format=mp3_44100_128",
                                 data=cuerpo, headers={"xi-api-key": clave, "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r, open(path, "wb") as f:
        f.write(r.read())

async def generar():
    frases = []
    for i, (_, _, texto) in enumerate(guion):
        if not texto.strip():
            frases.append(np.zeros(0, np.float32)); continue
        p = os.path.join(carpeta, f"frase-{i + 1}.mp3")
        if VOZ.startswith("eleven"):
            tipo = pieza["escenas"][i].get("tipo") if pieza else None
            eleven(texto, p, TONO.get(tipo, "[excited]" if i == 0 else "[playful]"))
        else:
            await edge_tts.Communicate(texto, VOZ, rate=VEL).save(p)
        s = leer(p)
        nz = np.nonzero(np.abs(s) > 0.005)[0]          # recorta silencios del principio y del final
        frases.append(s[nz[0]:nz[-1] + 1] if len(nz) else s)
    return frases

frases = asyncio.run(generar())
tiempos, t = [], 0.0
for (_, dur, _), s in zip(guion, frases):
    d = max(dur, len(s) / SR + 0.6) if len(s) else dur
    tiempos.append([round(t, 2), round(d, 2)])
    t += d
total = round(t + 0.3, 2)

voz = np.zeros(int(total * SR) + SR, np.float32)
for (t0, d), s, (_, dur, texto) in zip(tiempos, frases, guion):
    st = int((t0 + 0.15) * SR)
    voz[st:st + len(s)] += s
    if len(s):
        print(f"{t0:5.1f} s  {len(s) / SR:4.1f} s de voz en {d:4.1f} s  | {texto[:50]}")
voz = voz / max(1e-6, np.max(np.abs(voz))) * 0.9
with wave.open(os.path.join(carpeta, "voz.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((voz * 32767).astype(np.int16).tobytes())
# Pops de la música: mismos momentos que en el template (total del ticket, cifra, botón del cierre).
pops = []
for e, (t0, d) in zip(pieza.get("escenas", []), tiempos):
    tipo = e.get("tipo")
    if tipo == "ticket" and e.get("total"): pops.append(t0 + max(1.6, d - 1.5))
    elif tipo == "cifra": pops.append(t0 + 0.15)
    elif tipo == "cierre": pops.append(t0 + 0.9)
datos = dict(pieza, TIEMPOS=tiempos, total=total, pops=[round(p, 2) for p in pops])
json.dump(datos, open(os.path.join(carpeta, "datos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total", total, "s ·", VOZ)
