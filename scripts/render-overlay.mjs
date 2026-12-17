#!/usr/bin/env node
// Renderiza una capa de textos con fondo transparente, cuadro por cuadro (PNG con alfa).
// Uso: node scripts/render-overlay.mjs <template.html> <datos.json> <carpeta-salida> [fps=30]
// El template expone window.TOTAL, window.ready y window.cuadro(t). Lo usa scripts/reel-stock.py.
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const [tpl, datosArg, outDir, fpsArg = "30"] = process.argv.slice(2);
const fps = Number(fpsArg);
fs.mkdirSync(outDir, { recursive: true });
const datos = fs.readFileSync(path.resolve(datosArg), "utf-8");
const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.addInitScript(`window.PIEZA = ${datos};`);
  await page.goto(pathToFileURL(path.resolve(tpl)).href);
  await page.evaluate(() => window.ready);
  const total = await page.evaluate(() => window.TOTAL);
  const frames = Math.round(total * fps);
  for (let i = 0; i < frames; i++) {
    await page.evaluate(t => window.cuadro(t), i / fps);
    await page.screenshot({ path: path.join(outDir, `f${String(i).padStart(5, "0")}.png`), omitBackground: true });
  }
  console.log(JSON.stringify({ total, frames }));
} finally {
  await browser.close();
}
