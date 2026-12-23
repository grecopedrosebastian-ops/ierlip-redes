---
name: placa-diaria
description: Arma la placa diaria de novedades de @estudioierlip para Instagram (un Reel corto que rota estilo, color y ruiditos) con lo más relevante del día siguiente, sea un vencimiento, una novedad de ARCA o un dato útil, verificado en fuentes oficiales. La llama el workflow placa-diaria; no publica ni manda nada.
---

# placa-diaria

`/placa-diaria AAAA-MM-DD`: armás la placa para ESA fecha (el workflow corre la noche anterior). Sin argumento, hoy en Buenos Aires.

Corrés sin supervisión en GitHub Actions: **no hagas preguntas**, decidí con criterio y anotá lo dudoso. No uses git, no mandes mensajes y no busques tokens.

## 1. Contexto
- `docs/linea-editorial.md`.
- `state/placas-novedad.json` (`{"dias": [{"fecha", "tema", "estilo", "ruiditos", "titulo", "norma"}]}`): lo que ya salió. No repitas tema en 30 días, salvo un vencimiento de otro mes.
- `piezas/2027/portadas.json`: los videos ya programados (la fecha está en `nombre`). No repitas el tema del video de ese día.

## 2. Elegir UNA cosa, en este orden
1. Un vencimiento de ESA fecha que alcance a monotributistas, autónomos, responsables inscriptos o empleadores.
2. Una novedad de los últimos 3 días que le cambie algo al contribuyente común: ARCA (Boletín Oficial, primera sección; arca.gob.ar), ARBA o AGIP.
3. Un vencimiento importante de los próximos 2 a 10 días.
4. Un dato útil del momento (tope, trámite, error típico), si no hay nada de lo anterior.

Nada de aduana ni normas de nicho. Nada de política, ni funcionarios con nombre. No uses temas laborales en conflicto o discusión.

## 3. Verificar
- Fecha, monto, a quién alcanza y desde cuándo rige: leelos en la **fuente oficial** (boletinoficial.gob.ar, arca.gob.ar, afip.gob.ar, arba.gov.ar, agip.gob.ar, argentina.gob.ar). Una nota de prensa sirve para enterarte, no para confirmar.
- Fijate si hubo un cambio posterior: ARCA suele mover vencimientos con una resolución.
- Comprobá con código el día de la semana.
- Si no lo podés confirmar en una fuente oficial, elegí otro tema.

## 4. Escribir: `bot/salida/placa1/spec.json`
La placa es un **video corto** que rota de estilo, color y ruiditos. Pedí el turno y respetalo:
`python3 scripts/placa-turno.py AAAA-MM-DD` → `estilo`, `tema`, `ruiditos` y `si_no_sirve`.
Usá `si_no_sirve` solo si el tema no entra en el estilo que tocó (el 7 necesita una fecha). Mirá el ejemplo de ese estilo en `piezas/2027/novedades/ejemplos/estilo-N.json`.

Campos de **todos** los estilos (también se usan para la placa fija de respaldo):
- `estilo`, `tema`, `ruiditos`: los del turno. `musica`: 0.4.
- `seccion`: Vencimiento, Novedad, Ojo con esto o Para saber. `fecha`: "Mié 23/12".
- `titulo`: exactamente 3 líneas separadas por `|` (en el 2, 3 y 8 puede tener 4), de 3 a 11 caracteres cada una. Una palabra en `_color_` y la última línea entera en `*resaltado*`. Se tiene que entender solo.
- `detalle`: hasta 85 caracteres, con a quién le toca y qué tiene que hacer. `nota`: hasta 34, en minúscula, con el giro humano.

Además, según el estilo:
- **2 (cuadriculado con ícono):** `iconos`: dos de `assets/iconos-3d/web/` que tengan que ver (calendario, campana, chat, checklist, cronometro, documento-lupa, edificio, facturas, maletin, persona-alta, persona-baja, velocimetro).
- **3 (tablero de letras):** nada más.
- **5 (chat):** `chat`: 4 o 5 mensajes `{"de":"vos"|"el","x":"…"}`; "vos" es quien consulta y "el" es el estudio. Arranca con una situación reconocible (no con una pregunta) y hace esperar la respuesta. Hasta 45 caracteres por mensaje; uno solo de "el" lleva `"clave":true`, con hasta 14 caracteres y el dato. Es una charla inventada: sin nombres.
- **7 (almanaque):** `almanaque`: `{"mes":"DICIEMBRE","viejo":"24","nuevo":"23","pieViejo":"jueves","pieNuevo":"miércoles","nota":"vence el IVA"}`. `nuevo` es la fecha que importa; `viejo`, la que cambió o el día anterior. `letras`: `["CUIT 8 Y 9","HOY VENCE"]`, primero la línea ámbar de adelante y después la blanca, hasta 11 caracteres cada una.
- **8 (letras 3D):** nada más. Cuanto más corto el título, mejor.
- **9 (collage):** `tachado`: el número que ya no vale (por ejemplo "24"), solo si hay uno.

Voseo rioplatense, redacción propia. Sin fuentes en la imagen, sin textos ni logo de ARCA. Sin promesas de ahorro.

Mirá los cuadros con Read antes de entregar (tarda poco; no armes el video entero, lo hace el workflow):
`node scripts/placa-animada.mjs bot/salida/placa1/spec.json bot/salida/control.mp4 --cuadros 1.5,3,5.8` (en el chat, el último cuadro es el 12).
Si algo se corta, se pisa o no se entiende, acortá los textos y repetí.

## 5. Entregar en `bot/salida/`
- `placa1/spec.json`. Borrá los `control*` cuando termines.
- `placa1/texto.txt`: primera línea con emoji y el tema; 2 a 4 líneas de valor (con el número de la norma si hay); una pregunta concreta para comentar, con 👇; de 4 a 6 hashtags con #estudioierlip; y como última línea, `Hora sugerida: 09:00`.
- `meta.json`: `{"tipo":"novedad","auto_hora":"11:30","resumen":{"placa1":"<tema en una línea>"},"sources":[urls oficiales],"needs_review":[...]}`. Si Seba no contesta, la placa sale sola a las 11:30: **ningún dato sin confirmar puede ir en la placa ni en el texto**. En `needs_review` va solo lo que convenga que mire.
- Agregá la placa a `state/placas-novedad.json` con todos sus campos (sin `estilo` y `ruiditos` la rueda no avanza), conservando lo anterior.

Antes de terminar, revisá que los JSON sean válidos.
