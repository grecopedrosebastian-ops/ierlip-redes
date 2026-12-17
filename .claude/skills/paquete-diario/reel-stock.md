# Reel para Instagram, estilo "stock" (desde el 17/12/2026)

Seba lo pidió el 17/12: en **Instagram** los reels van con este estilo. Son tomas de un estudio contable (assets/broll/) con
títulos grandes animados, la paleta de IERLIP y música, **sin voz**. **TikTok sigue con el reel cómic con voz**
(`explicado.json`). Por eso, los días de reel armás **los dos**, sobre el mismo tema y con los mismos números:
- `reel/explicado.json`: el de siempre (reel-explicado.md). Va a TikTok.
- `reel/stock.json`: el de este archivo. Va a Instagram.
- `reel/texto.txt`: un solo caption para los dos.

Los jueves (`reel_solo_tiktok`) no hay `stock.json`: ese día Instagram lleva solo el carrusel.

## Estructura (20 a 26 s, de 6 a 8 escenas)
1. **gancho** (3 a 3,4 s): pregunta o frase que frena el dedo, con `tag` (Monotributo, RI, Pymes, Empleadores…).
2. De 4 a 6 escenas que cuentan el caso: **afirmacion**, **paso**, **barra**, **lista**, **dato** o **mito**. Alterná las
   variantes y no repitas la misma dos veces seguidas. Cada escena dura de 2,8 a 3,6 s (las listas, 3,6).
3. **cierre** (3,2 a 3,6 s): una promesa concreta + `cta` ("Escribinos por WhatsApp" o "Mandanos un DM").

## Variantes y campos
En `titulo`, `|` corta la línea y lo que va entre `*asteriscos*` sale en lila: marcá 1 a 3 palabras clave por escena.
Máximo 3 líneas por título y unos 16 caracteres por línea. `sub`, opcional, de hasta 60 caracteres.
| tipo | campos | uso |
|---|---|---|
| gancho | `tag`, `titulo` | la primera escena |
| afirmacion | `titulo`, `sub` | contexto o regla |
| paso | `num` ("1", "2"…), `titulo`, `sub` | pasos numerados (seguí la numeración entre paso, barra y lista) |
| barra | `num`, `titulo`, `etiqueta`, `valor` (0 a 1), `tope` (0 a 1) | "¿te pasás del tope?": si `valor` > `tope`, se pasa |
| lista | `num` (opcional), `titulo`, `items` (3, de hasta 22 caracteres) | requisitos, parámetros, papeles |
| dato | `numero` (entero), `prefijo` ("$"), `sufijo` (" meses", "%"), `titulo`, `sub` | un número que cuenta de 0 al valor |
| mito | `mito` (frase de hasta 45 caracteres), `realidad` (título) | mito tachado y la realidad |
| cierre | `titulo`, `cta` | la última escena |

Cada escena puede llevar `toma` (el nombre de un clip de assets/broll/, sin .mp4) y `desde` (el segundo del clip en el
que arranca). Si no ponés `toma`, el script rota las tomas sin repetir. Elegí tomas que acompañen el texto (por ejemplo,
la calculadora para las cuentas). El catálogo está en `assets/broll/LEEME.md`.

## Reglas
- Los números y datos son los mismos del reel de TikTok y están verificados en fuentes oficiales. Un `dato` sin fuente
  no va. Nunca montos de clientes reales.
- Textos cortos: en pantalla se leen 3 s. Si no entra, partí la idea en dos escenas.
- El texto queda entre la mitad y el tercio de abajo; el script ya deja libre el lugar del logo y de los botones.
- Ejemplo completo: `piezas/ejemplo/reel-stock.json`. Prueba local: `python scripts/reel-stock.py <stock.json> <salida.mp4>`.
