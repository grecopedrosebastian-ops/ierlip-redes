#!/usr/bin/env python3
"""Manda a Telegram las piezas sueltas de una carpeta (por ejemplo output/extra/fal), sin publicar nada.

Cada subcarpeta es una pieza: manda un aviso, los archivos sin comprimir (PNG en orden y MP4) y después
texto.txt como mensaje aparte, listo para copiar. Usa TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID y TELEGRAM_THREAD_ID.
Uso: python scripts/enviar-carpeta.py output/extra/fal "Título opcional"
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("tg", ROOT / "scripts" / "enviar-telegram.py")
tg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tg)


def main():
    carpeta = ROOT / sys.argv[1]
    titulo = sys.argv[2] if len(sys.argv) > 2 else carpeta.name
    piezas = sorted(p for p in carpeta.iterdir() if p.is_dir())
    tg.texto(f"📦 {titulo}: {len(piezas)} pieza(s). No se publicó nada.")
    for p in piezas:
        archivos = sorted(p.glob("*.png"), key=lambda x: (len(x.stem), x.stem)) + sorted(p.glob("*.mp4"))
        tg.texto(f"🧩 {p.name.upper()} · {len(archivos)} archivo(s), en este orden. El copy va en el mensaje siguiente.")
        for i in range(0, len(archivos), 10):
            tg.documentos(archivos[i:i + 10])
        t = p / "texto.txt"
        if t.exists():
            tg.texto(t.read_text(encoding="utf-8").strip())
    print("Enviado.")


if __name__ == "__main__":
    main()
