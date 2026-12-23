"""Qué estilo, color y ruiditos le tocan a la placa de una fecha.  Uso: python scripts/placa-turno.py AAAA-MM-DD
Rotan los estilos 7, 5, 2, 8 y 3 (elegidos por Seba el 23/12/2026) y el 9 (collage) sale cada tanto: 1 de cada 12 días.
Colores y ruiditos cambian todos los días. El color no repite el del video programado para esa fecha."""
import datetime as dt, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
RUEDA, COLORES, JUEGOS = [7, 5, 2, 8, 3], ["azul", "crema", "violeta"], ["clasico", "madera", "digital", "burbuja"]

def turno(fecha, dias, videos):
    previos = sorted((d for d in dias if d["fecha"] < fecha), key=lambda d: d["fecha"])
    con = [d for d in previos if d.get("estilo")]
    ult9 = [d["fecha"] for d in con if d["estilo"] == 9]
    desde = ult9[-1] if ult9 else con[0]["fecha"] if con else fecha
    normales = [d["estilo"] for d in con if d["estilo"] in RUEDA]
    sig = RUEDA[(RUEDA.index(normales[-1]) + 1) % len(RUEDA)] if normales else RUEDA[0]
    nueve = (dt.date.fromisoformat(fecha) - dt.date.fromisoformat(desde)).days >= (12 if ult9 else 8)
    ant = previos[-1]["tema"] if previos else "violeta"
    video = next((v["tema"] for v in videos if v["nombre"].startswith(fecha)), None)
    orden = [COLORES[(COLORES.index(ant) + k) % 3] for k in (1, 2)]
    juego = con[-1].get("ruiditos") if con else None
    return {"fecha": fecha, "estilo": 9 if nueve else sig, "si_no_sirve": sig if nueve else RUEDA[(RUEDA.index(sig) + 1) % len(RUEDA)],
            "tema": next(c for c in orden if c != video), "ruiditos": JUEGOS[(JUEGOS.index(juego) + 1) % 4] if juego else JUEGOS[0]}

if __name__ == "__main__":
    leer = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
    print(json.dumps(turno(sys.argv[1], leer("state/placas-novedad.json")["dias"], leer("piezas/2027/portadas.json")), ensure_ascii=False))
