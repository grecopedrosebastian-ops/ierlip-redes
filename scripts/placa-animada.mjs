#!/usr/bin/env node
// Placa de novedades en movimiento (Reel 9:16, con sonido). Estilos: 1 camino, 2 cuadriculado con ícono, 3 tablero, 4 bucle, 5 chat, 6 voz, 7 almanaque 3D, 8 letras 3D, 9 collage.  Uso: node scripts/placa-animada.mjs spec.json salida.mp4   (deja al lado salida.jpg, la portada)
import { chromium } from "playwright"; import fs from "node:fs"; import path from "node:path"; import { pathToFileURL } from "node:url"; import { spawn } from "node:child_process";
const [spec, out] = process.argv.slice(2), FPS = 30; const P = JSON.parse(fs.readFileSync(spec, "utf-8"));
P.liviano = !!process.env.CI; // en GitHub no hay placa de video
if (P.estilo === 5 && P.chat[1].t === undefined) { // tiempos según el largo de lo que hay que leer
  let t = 0; P.sonidos = [];
  P.chat.forEach((m, i) => { if (i) { m.escribe = m.de === "vos" ? 0 : m.clave ? 1.3 : .8; t += .75 + .032 * P.chat[i - 1].x.length + m.escribe; } m.t = +t.toFixed(2); if (m.escribe) P.sonidos.push(["tecleo", t - m.escribe, .35]); P.sonidos.push([m.clave ? "ding" : "pop", t + .02, m.clave ? .6 : .5]); });
  P.dur = +(t + 2.4).toFixed(1); P.portada = t + 1; P.musica = .4;
}
const DUR = P.dur || 7, E = P.estilo || 1; fs.mkdirSync(path.dirname(out), { recursive: true });
// Los estilos 7 y 8 usan three.js (módulos): hace falta servir el proyecto por http, solo en esta máquina.
import http from "node:http";
const TIPO = { ".html": "text/html", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
const srv = http.createServer((q, r) => { const f = path.join(process.cwd(), decodeURIComponent(q.url.split("?")[0])); if (!f.startsWith(process.cwd()) || !fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { "Content-Type": TIPO[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); });
await new Promise(r => srv.listen(0, "127.0.0.1", r)); const WEB = `http://127.0.0.1:${srv.address().port}/`;
const b = await chromium.launch({ args: ["--ignore-gpu-blocklist", "--enable-gpu", ...(process.platform === "win32" && !process.env.CI ? ["--use-angle=d3d11"] : ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on("pageerror", e => { console.error(e.message); process.exit(1); });
await p.goto(E > 8 ? WEB + "templates/placa-collage.html" : E > 6 ? WEB + "templates/placa-3d.html" : pathToFileURL(path.resolve(E > 3 ? "templates/placa-retencion.html" : "templates/placa-animada.html")).href);
await p.waitForFunction(() => window.poner);
await p.evaluate(P => poner(P), P); await p.evaluate(() => document.fonts.ready); await p.evaluate(P => poner(P), P); await p.waitForTimeout(250);
await p.evaluate(t => ir(t), 4); await p.waitForTimeout(150); await p.evaluate(t => ir(t), P.portada || 6); await p.waitForTimeout(150); await p.screenshot({ path: out.replace(/\.mp4$/, ".jpg"), type: "jpeg", quality: 93 });
if (process.argv[4] === "--cuadros") { for (const t of process.argv[5].split(",")) { await p.evaluate(t => ir(t), +t); await p.screenshot({ path: out.replace(/\.mp4$/, `-${t}.png`) }); } await b.close(); process.exit(0); }
// Sonidos: [archivo, segundo, volumen]
const S = { 1: [["pop", .05, .5], ["pop", .27, .5], ["pop", .49, .5], ["trazo", .6, .5], ["ding", 2.27, .55], ["swish", 2.75, .35], ["pop", 3.4, .35]],
  2: [["pop", .05, .5], ["pop", .27, .5], ["pop", .49, .5], ["trazo", .4, .3], ["pop", .87, .4], ["pop", 1.35, .4], ["pop", 1.82, .4], ["ding", 2.27, .55], ["swish", 2.75, .35], ["cambio", 4.4, .6]],
  3: [["tecleo", .05, .7], ["tecleo", 1.1, .6], ["ding", 2.4, .55], ["swish", 2.75, .35], ["pop", 3.4, .35]],
  7: [["trazo", .75, .7], ["swish", 1.5, .6], ["pop", 2.35, .5], ["pop", 2.6, .4], ["pop", 2.85, .5], ["pop", 3.1, .4], ["ding", 3.3, .5]],
  8: [["swish", .02, .4], ["pop", .12, .5], ["pop", .5, .5], ["pop", .95, .5], ["pop", 1.35, .6], ["ding", 2.15, .55], ["swish", 3.1, .3]],
  9: [["pop", .1, .4], ["cambio", .38, .5], ["trazo", 1, .7], ["cambio", 1.65, .6], ["cambio", 2, .6], ["cambio", 2.4, .7], ["trazo", 3, .6], ["cambio", 3.6, .5], ["ding", 4.1, .4]] }[E] || P.sonidos;
// Ruiditos: cambian de una placa a otra (scripts/ruiditos.py). Los originales suenan más bajo: se compensa.
const J = P.ruiditos && P.ruiditos !== "clasico" ? P.ruiditos : "", NIVEL = J ? { ding: .4, trazo: .16, tecleo: .3, cambio: .65, pop: .8, swish: .8 } : {};
const ent = S.flatMap(([f]) => ["-i", f.includes("/") ? f : `assets/sfx/${J ? `kits/${J}/` : ""}${f}.mp3`]);
const fil = S.map(([, t, v], i) => `[${i + 2}:a]${S[i][0] === "trazo" || S[i][0] === "tecleo" ? "atrim=0:1.6,afade=t=out:st=1.3:d=0.3," : ""}aresample=44100,volume=${v * (NIVEL[S[i][0]] ?? 1)},adelay=${Math.round(t * 1000)}:all=1[s${i}]`).join(";");
const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", FPS, "-c:v", "mjpeg", "-i", "-", "-stream_loop", "-1", "-i", "assets/audio/suave.wav", ...ent,
  "-filter_complex", `[1:a]aresample=44100,volume=${P.musica || .5}${E === 4 ? "" : `,afade=t=in:d=0.3,afade=t=out:st=${DUR - .7}:d=0.7`}[m];${fil};[m]${S.map((_, i) => `[s${i}]`).join("")}amix=inputs=${S.length + 1}:normalize=0:duration=longest,${E === 4 ? "volume=1.6,alimiter=limit=0.84," : "loudnorm=I=-16:TP=-1.5,"}aresample=44100[a]`,
  "-map", "0:v", "-map", "[a]", "-t", DUR, "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
for (let f = 0; f < FPS * DUR; f++) { await p.evaluate(t => ir(t), f / FPS); const j = await p.screenshot({ type: "jpeg", quality: 95 }); if (!ff.stdin.write(j)) await new Promise(r => ff.stdin.once("drain", r)); }
ff.stdin.end(); const c = await new Promise(r => ff.on("close", r)); await b.close(); srv.close(); process.exit(c);
