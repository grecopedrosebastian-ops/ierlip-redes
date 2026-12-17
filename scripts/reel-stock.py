"""Arma un reel "stock" (estilo aprobado el 17/12/2026): tomas de estudio contable + títulos animados + música.

Uso: python scripts/reel-stock.py <reel.json> <salida.mp4>

reel.json:
  {"musica": "assets/audio/reel-stock.mp3",          (opcional)
   "escenas": [{"tipo": "gancho", "dur": 3.2, "toma": "contadora-facturas", "desde": 1.0, ...textos}, ...,
               {"tipo": "cierre", "dur": 3.4, "titulo": "...", "cta": "Escribinos por WhatsApp"}]}
Las variantes y sus campos están en templates/reel-stock.html. "toma" es el nombre de un clip de assets/broll/
(sin extensión; puede ser un .mp4 o una foto .jpg/.png, que se anima con un acercamiento); si falta, se rotan las tomas del catálogo sin repetir. Requiere ffmpeg, node y Playwright.
"""
import json
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BROLL = ROOT / "assets" / "broll"
FPS = 30
# Color: más frío y apagado, como el video de referencia.
GRADE = "eq=contrast=1.06:saturation=0.78:brightness=-0.03,colorbalance=rs=-0.05:rm=-0.03:bs=0.08:bm=0.05"


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def main(reel_path, salida):
    reel = json.loads(Path(reel_path).read_text(encoding="utf-8"))
    escenas = reel["escenas"]
    salida = Path(salida).resolve()
    salida.parent.mkdir(parents=True, exist_ok=True)
    tomas = sorted(x for x in BROLL.iterdir() if x.suffix.lower() in (".mp4", ".jpg", ".png"))
    if not tomas:
        sys.exit("No hay tomas en assets/broll/")
    libres = random.Random(str(reel_path)).sample(tomas, len(tomas))
    tmp = Path(tempfile.mkdtemp(prefix="reel-stock-"))
    try:
        segs = []
        for i, e in enumerate(escenas):
            seg = tmp / f"s{i:02d}.mp4"
            d = float(e["dur"])
            if e["tipo"] == "cierre":   # la placa de cierre tapa todo: alcanza con negro
                ff("-f", "lavfi", "-i", f"color=c=0x0A192F:s=1080x1920:r={FPS}:d={d}", "-c:v", "libx264",
                   "-pix_fmt", "yuv420p", seg)
            else:
                clip = next((BROLL / f"{e['toma']}{x}" for x in (".mp4", ".jpg", ".png")
                             if (BROLL / f"{e['toma']}{x}").exists()), None) if e.get("toma") else None
                if not clip:
                    clip = libres.pop(0) if libres else random.choice(tomas)
                    e["toma"] = clip.stem
                if clip.suffix.lower() != ".mp4":   # foto: se le da movimiento con un acercamiento lento
                    e.setdefault("posicion", "abajo")   # el texto abajo para no taparle la cara a la persona
                    n = int(d * FPS)
                    vf = (f"scale=2376:4224:force_original_aspect_ratio=increase,crop=2376:4224,"
                          f"zoompan=z='1.04+0.10*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/3-(ih/zoom/3)':d={n}:s=1080x1920:fps={FPS},"
                          f"{GRADE},format=yuv420p")
                    ff("-loop", "1", "-i", clip, "-vf", vf, "-frames:v", n, "-r", FPS, "-c:v", "libx264",
                       "-preset", "fast", "-crf", "16", seg)
                    segs.append(seg)
                    continue
                largo = dur(clip)
                desde = min(float(e.get("desde", 0.3)), max(largo - d - 0.05, 0))
                vf = (f"fps={FPS},scale=1188:2112:force_original_aspect_ratio=increase,crop=1188:2112,"
                      f"zoompan=z='1+0.0016*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS},"
                      f"{GRADE},format=yuv420p")
                loop = ["-stream_loop", "-1"] if largo < desde + d else []
                ff(*loop, "-ss", desde, "-t", d, "-i", clip, "-vf", vf, "-an", "-r", FPS, "-c:v", "libx264",
                   "-preset", "fast", "-crf", "16", seg)
            segs.append(seg)
        lista = tmp / "lista.txt"
        lista.write_text("".join(f"file '{s.as_posix()}'\n" for s in segs), encoding="utf-8")
        fondo = tmp / "fondo.mp4"
        ff("-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", fondo)

        datos = tmp / "datos.json"
        datos.write_text(json.dumps({"escenas": escenas}, ensure_ascii=False), encoding="utf-8")
        cuadros = tmp / "cuadros"
        subprocess.run(["node", str(ROOT / "scripts" / "render-overlay.mjs"), str(ROOT / "templates" / "reel-stock.html"),
                        str(datos), str(cuadros), str(FPS)], check=True, shell=sys.platform == "win32")
        total = sum(float(e["dur"]) for e in escenas)

        # Música (baja al final) + un swish suave en cada corte.
        musica = ROOT / reel.get("musica", "assets/audio/reel-stock.mp3")
        swish = ROOT / "assets" / "sfx" / "swish.mp3"
        cortes, t = [], 0.0
        for e in escenas[:-1]:
            t += float(e["dur"])
            cortes.append(t)
        entradas = ["-i", musica] + sum((["-i", swish] for _ in cortes), [])
        filtros = [f"[0]atrim=0:{total},afade=t=out:st={total - 1.2}:d=1.2,volume=0.55[m]"]
        for k, c in enumerate(cortes, 1):
            ms = max(int((c - 0.15) * 1000), 0)
            filtros.append(f"[{k}]volume=0.35,adelay={ms}|{ms}[s{k}]")
        mezcla = "[m]" + "".join(f"[s{k}]" for k in range(1, len(cortes) + 1))
        filtros.append(f"{mezcla}amix=inputs={len(cortes) + 1}:normalize=0,alimiter=limit=0.95[a]")
        audio = tmp / "audio.wav"
        ff(*entradas, "-filter_complex", ";".join(filtros), "-map", "[a]", "-t", total, audio)

        ff("-i", fondo, "-framerate", FPS, "-i", cuadros / "f%05d.png", "-i", audio,
           "-filter_complex", "[0][1]overlay=0:0:format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
           "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", "-t", total, salida)
        print("OK", salida, f"{total:.1f}s", "tomas:", ", ".join(e.get("toma", "-") for e in escenas))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
