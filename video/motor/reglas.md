# Reglas de estilo (motor de videos tipo "Ricks Clips")

Leer antes de cada video nuevo, junto con `aprendizaje.md`.

## Look
- Personajes 2D planos (tarjetas, `src/characters.js`) dentro de un mundo 3D pintado con contorno de tinta (`ink()`).
- Colores saturados, luz cálida contra fondo frío; bloom suave, viñeta y grano.
- Cada video tiene **un personaje propio** con un rasgo que lo identifica (visera verde, gorra, bigote…).

## Cámara
- La cámara **casi nunca está quieta**: travelling, grúa, push-in o pull-back en cada plano.
- **Viaja a lo que nombra la narración** (dice "batería" → la cámara va a la batería).
- Cuando el personaje se asusta o se sorprende: **push-in a la cara**.
- Planos amplios y bajos para los lugares; primeros planos para las reacciones.

## Montaje
- Un plano cada 1–2 s. Transiciones: corte con punch-in, whip (barrido) y flash.
- Los cortes caen sobre palabras clave de la voz (`timeline.json`).

## Texto y sonido
- Subtítulos blancos en mayúsculas, de a dos palabras, a 0.7 de la altura.
- Carteles tipo píldora para datos (año, lugar, concepto).
- Siempre: música de fondo + efectos sincronizados (whoosh en barridos, golpes en sustos, ambiente del lugar).
- Voz: Nacho (Speko / Inworld), recortada y a 1.06×.

## Revisión (dos pasadas)
1. Mirar solo la imagen (hoja de contactos): anotar el segundo de cada problema.
2. Escuchar solo el audio: anotar el segundo de cada problema.
