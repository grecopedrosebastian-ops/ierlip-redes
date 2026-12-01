// Renderiza piezas/ads-dic26/placa.html en 1080×1080 y 1080×1920 (anuncio de Meta Ads, dic 2026).
import { chromium } from "playwright";
import { pathToFileURL } from "node:url";
import path from "node:path";

const url = pathToFileURL(path.resolve("piezas/ads-dic26/placa.html")).href;
const b = await chromium.launch();
for (const [w, h, hash, out] of [[1080, 1080, "", "placa-1x1.png"], [1080, 1920, "#v", "placa-9x16.png"]]) {
  const p = await b.newPage({ viewport: { width: w, height: h } });
  await p.goto(url + hash);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(500);
  await p.screenshot({ path: "piezas/ads-dic26/" + out });
  await p.close();
}
await b.close();
console.log("ok");
