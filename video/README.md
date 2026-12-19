# "Los aviones que no volvieron" — corto animado estilo "personajes 2D en un mundo 3D"

Short vertical (1080×1920, 30 fps, ~48 s) sobre Abraham Wald y el sesgo de supervivencia (1943).
Todo está hecho con código: el mundo 3D (Three.js), los personajes 2D redibujados en cada frame,
la cámara, la música y los efectos de sonido.

- `out/wald_short.mp4` — video final
- `script.json` — guion (6 tiempos: gancho, contexto, burlón, 3 escaladas, "Mirá", revelación)
- `src/world.js` — aeródromo inglés pintado a mano: colinas con parcelas, pasto 3D que se mece, árboles caricaturescos, contorno de tinta en todos los objetos, bombardero, agujeros de bala, hospital de campaña, utilería (tambores, cajas, jeep, bolsas de arena, chozas Nissen)
- `src/characters.js` — personajes 2D con esqueleto + IK, sombreado cel según el sol y sombra proyectada
- `src/main.js` — dirección: cámara gran angular en una sola toma, tripulación de fondo, día soleado que termina en hora dorada, subtítulos blancos de 1–2 palabras
- `tools/make_voice.py` — voz con Piper (`es_AR-daniela-high`) + tiempos por palabra con faster-whisper
- `tools/sound.py` — música y efectos sintetizados; `tools/render.mjs` — render en paralelo con Playwright

```bash
npm install
node tools/server.mjs          # vista previa en vivo: http://127.0.0.1:8080/?play
./build.sh                     # render completo + mezcla -> out/wald_short.mp4
```
