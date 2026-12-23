# IERLIP · Redes (proyecto para Claude Code)

Contenido de Instagram y TikTok para **Estudio Integral IERLIP** (@estudioierlip), estudio contable e impositivo argentino. Responsable: Seba (Hook Studio). Idioma de trabajo: español rioplatense, con voseo.

## Objetivo
Noviembre 2026 con contenido todos los días, **sin publicar nada sin el OK de Seba**:
- **Videos** (Reels y TikTok) del proyecto hermano, solo lunes y jueves (vencimientos) desde el 29/10; martes, viernes y domingos van historias animadas. Antes eran 20 videos `../ierlip-video-diario/ierlip-video-diario`. Llegan por Telegram y se programan en **TikTok Studio** (TikTok) y **Zoho Social** (Reels de Instagram), con el OK de Seba.
- **1 placa por día** (feed 1:1) y **1 historia por día** (9:16), informativas y de aprendizaje sobre ARCA, ARBA y AGIP. Las produce **este** proyecto.
- **1 video de "debate con criterio" por semana** (los martes), con @elpyme como referencia de energía.

## Decisiones aprobadas (27/10/2026)
1. Línea "debate con criterio", 1 por semana. Reglas en `docs/linea-editorial.md`.
2. Formatos: feed **1:1 (1080×1080)** desde el 29/10 (antes 4:5; al subir desde el celular se cortaba el logo) e historias **9:16 (1080×1920)**.
3. Estilos: **B · Papel** para las placas y **C · Tipográfico** para las historias y el debate. Detalle en `docs/estilos.md`.
4. **Carga (decidido el 27/10): Zoho Social Free** para Instagram y Facebook (1 marca, publicaciones sin límite) + **TikTok Studio** para TikTok (programador nativo, hasta ~10 días antes). Todo gratis. Metricool gratis (20 por mes) y Postiz en servidor propio quedaron descartados; la instalación de Postiz queda archivada en `infra/postiz/`. Nada se programa sin el OK de Seba.

## Estructura
```
CLAUDE.md                          este archivo
docs/linea-editorial.md            tono, pilares, reglas del debate
docs/estilos.md                    especificación visual B y C (colores, tipografías, medidas)
docs/referentes.md                 qué tomar de @contadoresenred, @elpyme y @arca_informa
config/calendario-noviembre-2026.json  30 días: placa + historia por día (tema, puntos, qué verificar)
templates/placa-papel.html         estilo B (portada / numero / pregunta / items / versus / tip / cierre; tema crema, azul o violeta)
templates/reel-personaje.html      reel "Lo que te diría tu contador" con personaje 3D (voz en off: scripts/reel-explicado.sh)
assets/personaje/                  clips del personaje (sin audio); los recorta scripts/personaje.py
templates/reel-explicado.html      estilo anterior en papel crema (archivado)
templates/reel-cortes.html         reel 9:16 con cortes cada 2,4 s (música: scripts/audio-reel.py)
templates/historia-tipografica.html estilo C, historia
templates/placa-debate.html        estilo C, placa de debate
scripts/render.mjs                 JSON → PNG con Playwright
piezas/<fecha>/*.json              especificaciones de cada pieza (las escribe Claude)
output/<fecha>/                    PNG + caption.txt + meta.json (no se versiona)
claude-skills/contenido-diario/    skill del día (mover a .claude/skills, ver abajo)
assets/logo/ierlip-logo.png        logo (lo sube Seba)
```

## Primera vez (hacelo vos, Claude Code, al abrir el proyecto)
1. `npm run setup` (instala Playwright, Chromium y las fuentes de @fontsource).
2. Mové la skill a su lugar: `mkdir -p .claude/skills && cp -r claude-skills/contenido-diario .claude/skills/`. No se pudo crear directo desde Cowork porque `.claude/` estaba protegida.
3. Pedile a Seba el logo y guardalo en `assets/logo/ierlip-logo.png` (PNG con fondo transparente). Sin logo, las placas muestran el texto "ESTUDIO IERLIP".
4. Probá el render: `node scripts/render.mjs piezas/ejemplo/placa.json piezas/ejemplo/historia.json piezas/ejemplo/debate.json` y mostrale los PNG a Seba con Read. **Los templates nunca se renderizaron:** es esperable tener que ajustar espaciados en esta primera prueba.
5. Inicializá git si Seba quiere versionarlo (`git init`, repo privado).

## Uso diario
- `/contenido-diario 2026-11-02` produce la placa y la historia de esa fecha (ver la skill).
- Para hacer una semana por adelantado, corré la skill por cada fecha y mostrá los PNG antes de cargar nada.

## Estado del proyecto de videos (`../ierlip-video-diario/ierlip-video-diario`)
Cambios hechos el 22 y el 27/10, **solo en la copia local, sin push**:
- `config/topics.json → calendario`: 20 videos con fecha. Los martes 3, 10, 17 y 24 son de **debate** (`"linea": "debate"`).
- `scripts/pick_format.py`: usa el calendario si la fecha figura y pasa `slot` y `topic.linea` a `state/today.json`.
- `scripts/publish_queue.py` (nuevo) y un paso nuevo en `.github/workflows/daily-video.yml`: sube el video a R2 (bucket S3 compatible), anota fecha, link y caption en `state/queue.json` y manda el link por Telegram. Si faltan los secretos `S3_*`, no hace nada.
- `README.md`: sección "Calendario con fecha fija y cola de publicación".
- **Falta aplicar a mano** (Cowork no pudo editar `.claude/`): agregar a `.claude/skills/daily-video/SKILL.md`, sección 2, esta viñeta:
  > **Línea "debate con criterio"** (`topic.linea == "debate"`, aprobada por Seba, 1 por semana): se permite plantear un tema que genere opinión (burocracia, presión fiscal, trámites) desde la experiencia del contribuyente, con un dato verificado y una pregunta abierta en pantalla y en el caption. Sigue prohibido: partidos, políticos o funcionarios con nombre, burlas a empleados de ARCA/ARBA/AGIP, sugerir no pagar o evadir, cifras sin fuente y parodias de marcas, películas o personas reales. Estilo: POV tipográfico azul marino con la palabra clave en ámbar.
- **Antes del push:** la copia local tiene un solo commit ("inicio") y GitHub va adelantado, porque el pipeline ya usa personajes realistas. Hacer `git pull`, resolver conflictos y mostrarle el diff a Seba antes de `git push`.

## Pendientes
- [ ] Seba: `git pull` y push del repo de videos (después de revisar el diff).
- [ ] Seba: crear el bucket público en Cloudflare R2 y cargar los secretos `S3_ENDPOINT_URL`, `S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY` y `S3_PUBLIC_BASE_URL`.
- [ ] Con la URL pública de `ierlip/queue.json`: programar cada video en su fecha en TikTok Studio y en Zoho (Reel), con el OK de Seba.
- [x] Primera prueba de render y estilo nuevo aprobado en Design (27/10).
- [ ] Seba: crear la cuenta de Zoho Social Free, conectar Instagram (cuenta business) y la página de Facebook, y confirmar si el plan gratis programa historias.
- [ ] Seba: pasar TikTok a cuenta Business o Creator (TikTok Studio solo programa desde la compu y en esas cuentas).
- [ ] Opcional: conectar LinkedIn (página de la empresa) en Zoho; entra en los 6 canales del plan gratis.

## Carga en redes (Zoho Social + TikTok Studio)
- Cada semana: `python scripts/paquete-carga.py <desde> <hasta>` arma `carga/<desde>_<hasta>/` con una carpeta por día (archivos numerados en el orden de carga, caption y horario) y `CARGA.md`, la planilla con todo lo que hay que programar y lo que hay que verificar antes.
- **Zoho Social Free** (Instagram y Facebook): carruseles, Reels y, si el plan lo permite, historias sin sticker. No tiene API: la carga la hace Seba o Claude desde Chrome **con el OK de Seba antes de cada tanda**.
- **TikTok Studio** (tiktok.com/tiktokstudio, desde la compu): videos del proyecto hermano, hasta ~10 días antes.
- **Historias con sticker nativo** (encuesta, cuestionario, cuenta regresiva, preguntas, link): siempre a mano desde el celular a las 09:00.
- Horarios (datos de la cuenta): Instagram a las 10 h los días hábiles y a las 18 h como segundo pico; TikTok a las 10, 12 y 18 h. Videos a las 10:00 o 18:00 según el calendario. Placas: 12:00 en días hábiles y 11:00 los fines de semana. Historias: 09:00. Zona horaria America/Buenos_Aires.
- Metricool (blogId 6874988) queda conectado pero sin uso.

## Bot de comandos de Telegram (`.github/workflows/telegram-bot.yml`)
- Cada 5 minutos lee los mensajes del chat de Seba (solo ese chat). Comandos: `/placa`, `/historia`, `/aviso`, `/encuesta`, `/cambiar`, `/video`, `/estado`, `/ayuda`. `/video [formato] [tema]` lanza el workflow del repo de videos (secreto `VIDEOS_TOKEN`).
- Claude arma la pieza con la skill `.claude/skills/bot-pedido`, verificando datos en fuentes oficiales; se renderiza con los templates del proyecto y se manda como archivo. No publica nada.
- `state/bot-ultimo.json` guarda la última pieza para `/cambiar`. Código: `scripts/bot/telegram_bot.py`.
- Necesita en los Secrets del repo: `TELEGRAM_*` (ya cargados) y `CLAUDE_CODE_OAUTH_TOKEN` o `ANTHROPIC_API_KEY`.
- Reemplaza al bot armado en Cowork, que dejó de funcionar el 28/10.

## Paquete diario: 1 publicación por día (`.github/workflows/paquete-diario.yml`, desde el 03/11; formato actual desde el 19/11)
- **Desde el 19/11 (auditoría: 80 seguidores, 1-2 likes y 0 comentarios por publicación):** una sola publicación por día, alternando **reel** (lun, mié, vie y dom) y **carrusel** (mar, jue y sáb), siempre con una pregunta para comentar en el copy. Los jueves llega además un **reel con voz solo para TikTok** (Seba lo sube a mano; no entra a la cola de Instagram). El guion a cámara quedó en pausa: Seba no graba por ahora. La tabla está en la sección 2 de la skill; lo de abajo describe los formatos.
- Se arma **la noche anterior** (cron 19:07, o a mano desde Actions) y llega por Telegram para revisar. Los botones para autorizar llegan a las **9:00** del día y, si no hubo respuesta, un recordatorio a las **15:00** (pedido de Seba: autorizar antes de las 11:30 y entre las 15 y las 18). Skill: `.claude/skills/paquete-diario`.
- **Placa 1 (actualidad):** la novedad de ARCA de los últimos 3 días (si no hay, de ARBA o AGIP, o el próximo vencimiento). **Placa 2 (servicio):** la pregunta frecuente, mito o realidad, un trámite o el dato del mes. Horarios sugeridos: 10:00 y 15:00.
- **Reel de Instagram desde el 17/12 (estilo "stock"):** tomas de estudio contable (`assets/broll/`, hechas con Gemini; el personaje es el contador titular, sobre fotos del estudio real) + títulos animados en Anton con la paleta azul/violeta + música, sin voz. Variantes: gancho, afirmación, paso, barra, lista, dato, mito y cierre. `templates/reel-stock.html` + `python scripts/reel-stock.py <stock.json> <salida.mp4>`; reglas en `.claude/skills/paquete-diario/reel-stock.md`. **TikTok sigue con el reel cómic con voz** (en la cola, `reel/reel.mp4` es el de TikTok y `reel/reel-ig.mp4` el de Instagram).
- **Formato de reel desde el 26/11:** estilo cómic con personaje 3D, voz de Franco, 30 a 40 s y polémica con criterio (`reel-explicado.md`). Lo de voz y template que sigue abajo describe el formato anterior.
- **Reel "Lo que te diría tu contador"** (desde el 07/11): un caso con números para emprendedores, principiantes y pymes, con una línea por día (lun ¿Te conviene?, mar ¿Garpa?, mié Primeros pasos, jue Pagar tarde sale caro, vie Pyme: ¿cuánto cuesta de verdad?, sáb ¿Garpa? desde casa, dom Consejo con números). Detalle en `.claude/skills/paquete-diario/reel-explicado.md`. Se arma con `bash scripts/reel-explicado.sh <explicado.json> <salida.mp4>`: voz de ElevenLabs (Juan; secretos `ELEVENLABS_API_KEY` y `ELEVENLABS_VOICE_ID`, plan Starter: alcanza para uno por día), música de `scripts/audio-explicado.py` y `templates/reel-explicado.html`. Si ElevenLabs falla, sale con la voz gratis de respaldo (edge-tts) y avisa por Telegram. Hora sugerida: 18:00 (lun y jue, 20:00). El reel corto de cortes (`templates/reel-cortes.html`) queda disponible pero ya no sale en el paquete.
- **Variedad:** `placa-papel` tiene `tema` crema, azul o violeta, y portadas `portada`, `numero` o `pregunta`, más el interior `versus`. La skill rota todo con `state/paquete-vistas.json`.
- Reemplaza a `arca-diario.yml` y a `historia-animada.yml`, que quedaron sin cron (se pueden correr a mano). El Instagram de ARCA no se lee de forma automática: se usan las fuentes oficiales. Nunca copiar textos, imágenes ni logo de ARCA.

## Publicación automática (`.github/workflows/publicar.yml`, desde el 18/11)
- El paquete diario llega con los botones "¿Publico el paquete de hoy?" (o `/publicar todo|placas|reel|nada`). Con el OK, `scripts/publicar.py` lo sube a Instagram (y a Facebook si está `FB_PAGE_ID`) por la API de Meta, cada pieza a su hora. **Desde el 17/12 (pedido de Seba): si a las 18:00 no respondió, se publica todo igual**; solo "nada" frena la publicación (`PUBLICAR_AUTO=0` lo apaga). Los reels van también a TikTok por Metricool (tarea local `ierlip-tiktok-metricool`), salvo los descartados.
- Las piezas quedan en la rama `publicar` (`cola/<fecha>/`); el repo tiene que seguir público. Secretos: `META_ACCESS_TOKEN`, `IG_USER_ID`, `FB_PAGE_ID`. Configuración y límites: `docs/publicar-meta.md`. Reemplaza a Metricool (se terminó el plan gratis).

## Placa diaria de novedades (`.github/workflows/placa-diaria.yml`, desde el 24/12/2026)
- Una placa 4:5 por día para Instagram, con el estilo de las portadas 2027 y lo más relevante del día (vencimiento, ARCA, ARBA, AGIP). Skill `.claude/skills/placa-diaria`; `templates/placa-novedad.html` + `node scripts/placa-novedad.mjs <spec.json> <salida.jpg|png>`.
- Llega por Telegram la noche anterior; a las 9:00 llegan los botones. Si Seba no contesta, **sale igual a las 11:30** (pedido del 22/12); solo "No publicar" la frena. Desde el 23/12 es un **video corto (Reel) con portada**: rota los estilos 7 almanaque 3D, 5 chat, 2 cuadriculado con ícono, 8 letras 3D y 3 tablero, con el 9 collage cada 12 días; el color y los ruiditos cambian todos los días (`scripts/placa-turno.py`, `scripts/placa-animada.mjs`, `scripts/ruiditos.py`). Si el video falla, sale la placa fija. Publica `publicar.yml` por la API de Instagram: no usa el cupo de 20 de Metricool ni va a Facebook.
- `paquete-diario.yml` sigue en pausa: los dos usan la misma cola por fecha, así que no pueden correr juntos.

## Informes mensuales y publicidad (desde el 1/12/2026)
- Servicios: Informe Mensual para monotributistas ($15.000 por mes) e Informe Parcial para RI y empresas ($25.000 por mes, llega el 26). El alta es sin cargo.
- Dos videos de 1080×1920 con la voz "Franco" de ElevenLabs y su fuente para regenerarlos, en `informes/`.
- Plan de publicidad de $100.000: Meta del 3 al 16/12 y TikTok "Promocionar". **No se lanzó nada.**
- Reglas y detalle: `docs/informes-y-publicidad.md`. Nunca datos reales de clientes. Nada se lanza sin el OK de Seba y del estudio.

## Reglas no negociables
- No publicar, no programar con publicación automática y no hacer push sin el OK de Seba. Mostrar los cambios antes.
- Verificar todo dato fiscal en fuentes oficiales. Lo dudoso va a "VERIFICAR ANTES DE PUBLICAR".
- No tocar `state/history.json` del repo de videos a mano.
- No inventar estadísticas. No usar marcas ni personas reales.

## Fuentes usadas en la planificación
- Vencimientos de noviembre 2026: https://yo-facturo.com/vencimientos/noviembre-2026/ (referencial, confirmar en arca.gob.ar)
- Feriados del 9, 10 y 11/11 (Decreto 1103/2026): https://chequeado.com/el-explicador/visita-del-papa-leon-xiv-cuales-son-los-feriados-del-9-10-y-11-de-noviembre-y-donde-rigen/ · https://www.forbesargentina.com/today/visita-papa-leon-xiv-argentina-gobierno-decreto-9-noviembre-sera-feriado-nacional-n98511
- Feriado del 23/11: https://www.lanacion.com.ar/feriados/2026/noviembre/
- Referencia de debate: https://www.instagram.com/elpyme/ · Perfil propio: https://www.instagram.com/estudioierlip/
- Plan de videos completo: `../IERLIP_plan_videos_noviembre_2026.html`
