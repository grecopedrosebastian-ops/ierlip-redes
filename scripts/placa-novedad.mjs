#!/usr/bin/env node
// Placa diaria de novedades.  Uso: node scripts/placa-novedad.mjs spec.json salida.jpg|png
import { chromium } from "playwright"; import fs from "node:fs"; import path from "node:path"; import { pathToFileURL } from "node:url";
const [spec, out] = process.argv.slice(2); fs.mkdirSync(path.dirname(out), { recursive: true });
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
await p.goto(pathToFileURL(path.resolve("templates/placa-novedad.html")).href);
const P = JSON.parse(fs.readFileSync(spec, "utf-8"));
await p.evaluate(P => poner(P), P); await p.evaluate(() => document.fonts.ready); await p.evaluate(P => poner(P), P); await p.waitForTimeout(250);
await p.screenshot(out.endsWith(".png") ? { path: out } : { path: out, type: "jpeg", quality: 93 }); await b.close();
