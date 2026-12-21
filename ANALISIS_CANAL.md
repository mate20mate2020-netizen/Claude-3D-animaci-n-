# Análisis del canal SoyGelo (@gelo2mc) y cómo replicar su formato

Datos tomados de vidIQ el 21/12/2026 (los 50 Shorts más vistos del canal).

## Qué es el canal

- **SoyGelo** (Argentina), en español. Tiene unos 4-5 M de suscriptores y más de 1.600 M de vistas.
- Sube **solo Shorts verticales** con animación 3D estilo Roblox: personajes de bloques con ropa del catálogo de
  Roblox, rebotes exagerados, un corte de cámara cada 1-2 segundos y subtítulos de una sola palabra.
- Tiene un narrador en primera persona ("Nos mudamos un domingo...", "Tomé un rastrillo...").
- Publica **varias veces por día**: en octubre de 2026 salieron 3-4 Shorts diarios.

## Los números que importan

| dato | valor |
|---|---|
| duración típica | **1:45 - 2:20** (casi todos rondan los 2 minutos) |
| vistas de los 10 mejores | 30 - 51 M cada uno |
| likes/vistas | ~2-3 % (muy alto para Shorts) |
| mejor video | "NADIE PISA EL SUELO!" (51 M) |

## La fórmula de los títulos

Siempre en MAYÚSCULAS, con signos de exclamación y **una regla imposible**:

- **"AQUÍ NADIE ___!!!"**: NADIE PISA EL SUELO, NADIE USA LAS MANOS, NADIE DICE SU NOMBRE, AQUÍ NADIE PARPADEA,
  AQUÍ NADIE RESPIRA...
- **"EN ESTE PUEBLO / EN ESTE MUNDO ___"**: EN ESTE MUNDO TU HIJO NACE MALDITO, EN ESTE PUEBLO SI TE RÍES PIERDES...
- **"SI ___, ___"** (regla + consecuencia): SI MIENTES, CRECES. SI PASAS UN AÑO SIN NOVIA, TE VUELVES ESTATUA. SI
  SACAS UN 0, DESAPARECES...

La regla siempre es **visual** (algo le pasa al cuerpo o al pueblo) y tiene una **consecuencia grave en tono de
caricatura**.

## La estructura del guion (medida en "NADIE PISA EL SUELO", 2:04)

| tiempo | qué pasa | ejemplo |
|---|---|---|
| 0-3 s | la regla en la primera frase | "En este pueblo nadie pisa el suelo desde hace 100 años" |
| 3-16 s | una ráfaga de ejemplos graciosos del mundo, uno por plano | zancos, puentes de soga, la abuela en tirolesa, el perro con 4 zanquitos |
| ~16 s | la amenaza | "dicen que el suelo está vivo y al que lo pisa se lo lleva" |
| 16-50 s | **el narrador está del lado perdedor** de la regla | se mudan, él pisa el pasto, lo llaman "pies sucios" |
| ~50 s | alguien cae y "se lo lleva" el suelo | Don Beto, el panadero |
| 1:00 | un villano con cara | el alcalde de uñas larguísimas lo manda a bajar descalzo |
| 1:15-1:35 | **el giro** ("entonces entendí...") | el pueblo está sobre un gigante dormido; el "trueno" era su risa |
| 1:35-1:55 | se resuelve con la pista que se dio al principio | solo quería que le rasquen la espalda |
| final | remate gracioso que vuelve al principio | el alcalde, con sus uñas, rasca por 99 años más |
| cierre | pedido de like | "Dale like y suscríbete o te toca rascar como al alcalde" |

Claves del ritmo: frases cortas, unas 4 palabras por segundo, **una imagen nueva por segundo**, un giro cada 8-10
segundos. Nunca termina con una moraleja; termina con un chiste. El pedido de like también es un chiste ligado a la
historia.

## Cómo se replica: Town Story Engine

La skill que pediste es **Town Story Engine** ([CocajolaOffical/town-story-engine](https://github.com/CocajolaOffical/town-story-engine),
licencia MIT). Hace este mismo formato ("In this town...") en tu propia computadora: Blender dibuja y Python hace
todo lo demás. Trae 4 skills para Claude Code:

| skill | para qué |
|---|---|
| `setup` | instala Python, FFmpeg y Blender y prueba que todo funciona |
| `town-story-scripts` | escribe guiones con la estructura de arriba (regla, ejemplos, la pista, el giro, el remate) |
| `make-town-video` | guion → personajes → puesta en escena → voz → revisión → render |
| `new-character` | crea personajes nuevos mezclando ropa o desde el catálogo de Roblox |

Está instalada en `town-story-engine/` (ver `instalar.sh`). Le agregué **`audio_tools/voice_es.py`**: voz en español
sin internet (Kokoro, voz `em_alex`) y tiempos de cada palabra con faster-whisper, porque el alineador original solo
entiende inglés.

### Otras skills útiles que ya tenés conectadas (vidIQ)

- `vidiq-packaging-studio`: títulos y miniaturas con puntaje.
- `vidiq-idea-to-short` y `vidiq-shorts-inspiration`: ideas nuevas a partir de lo que está funcionando.
- `vidiq-video-breakdown`: análisis de cualquier video de referencia.

## Primer video hecho: "SI MIENTES, TE HUNDES EN EL SUELO!!!"

Carpeta: `videos/mentira_hunde/`. Son 49 s en español y siguen la fórmula: la regla en la primera frase, dos
ejemplos (el compañero con la tarea, la señora del comedor), el papá que miente para no ponerte triste, la pista
("la verdad vergonzosa te dispara hacia arriba"), el clímax con la lucecita de noche y un remate que vuelve al
comedor del principio.

Ideas para los próximos, en el mismo estilo:
1. **AQUÍ NADIE PUEDE ESTORNUDAR!!!**: cada estornudo te lanza volando.
2. **SI TE QUEDAS DORMIDO EN CLASE, TE VUELVES PALOMA!!!**
3. **EN ESTE PUEBLO, CADA SEGUIDOR TE SIGUE DE VERDAD!!!**: una multitud camina detrás tuyo.

### Cómo se hizo (y cómo hacer el próximo)

1. Guion: `videos/mentira_hunde/script.txt`.
2. Puesta en escena: `videos/mentira_hunde/plan.json` (17 escenas, `make_video.py check` sin problemas).
3. Voz: `python3 audio_tools/voice_es.py bounce/clips/<nombre> 55`.
4. Dibujo: en esta nube no hay placa de video, así que se dibujó a 540x960 con 2 muestras
   (`story_render.py --res 540x960 --samples 2`, ~1 h 15 min) y se escaló a 1080x1920 con FFmpeg.
   En una PC con placa de video, `python3 make_video.py final <nombre>` lo hace directo en calidad completa.
5. Resultado: `videos/mentira_hunde/si_mientes_te_hundes.mp4` (1080x1920, 49 s) y `miniatura.jpg`.

Música: por ahora tiene un fondo suave generado automáticamente. Para música real, bajá un tema instrumental de la
Biblioteca de audio de YouTube, guardalo como `bounce/clips/mentira_hunde/audio/music.mp3` y corré
`python3 make_video.py post mentira_hunde`.

## Segundo video: "SI COPIAS, TE VUELVES PALOMA!!!"

Carpeta: `videos/palomas/`. Son 66 s, con el guion y el audio de ElevenLabs que mandaste, usados tal cual (sin
recortar pausas). Para este video:

- **Escenario nuevo `classroom`:** un salón de clases con pizarrón "EXAMEN FINAL", 6 pupitres con hoja de examen
  y lápiz, sillas (`"do": "sit", "on": "desk1".."desk6"`) y el escritorio del maestro. Queda guardado para
  próximos videos (`herramientas/engine/bounce/render/setlib/classroom.py`).
- **Palomas:** con el sistema de criaturas de la skill (`"style": "pigeon"`). Se usó el verbo `turkey` para el
  "¡puf!" y `unturkey` para volver a ser persona.
- **Tu propio audio:** si ponés tu grabación en `bounce/clips/<nombre>/audio/vo_raw.mp3`,
  `python3 audio_tools/voice_es.py bounce/clips/<nombre>` la respeta y solo calcula el tiempo de cada palabra.

## Canal de referencia 2: Custerk Blox (@custerkbloxy)

- 2,95 M de suscriptores; México, en español; casi todo Shorts de ~2:15-2:40. Creció muy rápido (+55 % de suscriptores en 30 días, 1.300 M de vistas en Shorts en un mes).
- Títulos: una prohibición en MAYÚSCULAS + 😭 ("NO BAJES LAS ESCALERAS 😭", "NO PISES EL COLOR 😭", "NO TE CORTES EL CABELLO 😭", "CUIDADO CON LA LAVA 😭"). Los más vistos superan 47 M.
- Protagonista: un muñeco **todo blanco** (como nuestro Pacu) contando en primera persona.
- Imagen: luz cálida, colores saturados, primeros planos con fondo desenfocado, carteles negros con borde naranja ("MARTES", precios "$12"), subtítulos de una palabra blancos con borde negro y palabras clave en rojo.
- Diferencia con SoyGelo: SoyGelo usa "EN ESTE PUEBLO..." / "AQUÍ NADIE..."; Custerk usa la orden directa "NO ___ 😭". Mezcla para nuestros videos: abrir con "En este pueblo, si ___" (Gelo) y titular "NO ___ 😭" (Custerk).

### Video de prueba (6 s): `videos/prueba_custerk/prueba_no_te_rias.mp4`
"En este pueblo, si te ríes, te quedas sin ropa. Aquí nadie se ríe nunca. Pero yo me reí." Pacu en bóxer, cartel "NO TE RÍAS", colores cálidos y zoom final. Plan: `herramientas/plan_prueba_custerk.py`.
