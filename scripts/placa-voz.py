"""Voz y tiempos para la placa animada estilo 6 (voz + dato tapado).
Uso: python scripts/placa-voz.py spec.json salida-con-tiempos.json   (deja al lado el .wav)
Cada escena: {"voz", "titulo", "palabra" (cuándo se destapa el dato), "tapar", "nota"}. Voz gratis de edge-tts: spec["voz"]."""
import asyncio, json, os, subprocess, sys, wave
import edge_tts, numpy as np
SR, AIRE = 44100, .22
ent, sal = sys.argv[1:3]; P = json.load(open(ent, encoding="utf-8")); wav = os.path.splitext(sal)[0] + ".wav"
async def decir(txt):
    a, pal = b"", []
    async for c in edge_tts.Communicate(txt, P.get("voz", "es-AR-TomasNeural"), rate=P.get("velocidad", "+8%"), boundary="WordBoundary").stream():
        if c["type"] == "audio": a += c["data"]
        elif c["type"] == "WordBoundary": pal.append((c["text"].lower(), c["offset"] / 1e7))
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], input=a, capture_output=True, check=True).stdout
    return np.frombuffer(r, np.int16).astype(np.float32) / 32768, pal
async def todo(): return [await decir(e["voz"]) for e in P["escenas"]]
t, x = .08, [np.zeros(int(.08 * SR), np.float32)]
for e, (y, pal) in zip(P["escenas"], asyncio.run(todo())):
    v = np.where(np.abs(y) > .012)[0]; i, f = max(0, v[0] - 900), min(len(y), v[-1] + 2500); y = y[i:f]
    k = [s for w, s in pal if e.get("palabra", "").lower() and e["palabra"].lower() in w]
    assert k or not e.get("tapar"), f"No encontré la palabra {e.get('palabra')} en {pal}"
    e["ini"] = 0 if t < .1 else t - .05; e["clave"] = t + (k[0] - i / SR if k else 0); t += len(y) / SR + e.get("aire", AIRE); e["fin"] = t - .05
    x += [y, np.zeros(int(e.get("aire", AIRE) * SR), np.float32)]
P["dur"] = round(t + P.get("cola", .9), 1); x = np.concatenate(x); x = x / np.abs(x).max() * .9
P["vol"] = [round(float(min(1, np.sqrt(np.mean(x[int(n * SR / 30):int((n + 1) * SR / 30)] ** 2)) * 5)), 2) if (n + 1) * SR / 30 < len(x) else 0 for n in range(int(P["dur"] * 30) + 1)]
w = wave.open(wav, "wb"); w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
P["sonidos"] = [[wav.replace("\\", "/"), 0, 1]] + [["ding" if e.get("tapar") else "pop", max(0, e["clave"] if e.get("tapar") else e["ini"]), .3] for e in P["escenas"]]
P["portada"] = P["escenas"][1]["fin"] - .15
json.dump(P, open(sal, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(P["dur"], [(round(e["ini"], 2), round(e["clave"], 2)) for e in P["escenas"]])
