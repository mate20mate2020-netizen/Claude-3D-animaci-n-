# Aprendizajes (se agrega una línea por cada error encontrado)

- La cabeza del personaje está en y≈1.41, no en 1.62: apuntar ahí la cámara en los primeros planos.
- Primer plano a menos de 1 m con fov 46: la cara tapa todo. Usar 1.5–2 m y fov ≈40, y empujar desde ahí.
- Objetos chicos sobre una mesa (telégrafo): la cámara alta y en 3/4, no a ras; las piezas oscuras parecen manchas.
- Luz de aurora fuerte en interiores lo tiñe todo: bajarla a ~0.15 adentro.
- Arena con luz roja de aurora se ve rosa: usar arena más oscura y luz de aurora más baja.
- Los personajes se tiñen con `material.color` (por ejemplo, #ffe6c8 bajo luz cálida).
- Los cabos y las jarcias cruzan el cuadro en planos cerrados: quitarlos o reencuadrar.
- YouTube con yt-dlp pide login; las transcripciones salen por Firecrawl/Alexandria (youtube-com).
- Personajes v2 (medidos sobre la referencia): cabeza ancha (alto/ancho 0.94) con coronilla en punta y mentón angosto; contorno ciruela #241726 más grueso del lado en sombra; brazos y piernas de un solo trazo fino; manos = puntos de tinta; ojos de párpado caído por defecto y ojos blancos grandes en el susto; sin rubor ni brillo en los ojos.

## Video "El chicle de Santa Anna" (44.5 s, 27 planos, 8 sets)
- Guion largo (17 líneas): un set por "lugar" separado en X (mapa, NY, selva, cuarto, taller, almacén, farmacia, tiendita) y un `LOOK` por set; los planos solo eligen set + cámara.
- Mapa histórico: canvas con territorio perdido cuya opacidad sigue la palabra "perdió"; el personaje gigante (scale 7) encima del mapa lee mucho mejor que un mapa solo.
- Selva/bosques: nunca dejar vegetación a menos de ~9 m de la cámara, si no el plano queda todo verde.
- Objetos oscuros (ollas) cerca de cámara se ven como manchas: aclarar el color (#7a7a84) y alejar la cámara.
- Personajes v2 ampliados: pata de palo, falda, delantal, banda tricolor, charreteras, barba, trenzas, sombrero de copa, brazos shrug/hold, escala para niños.
- Sonido: monedas en "ganancias/rico", trombón triste en "Nada sirve", clink de centavo, brillo ascendente en la idea, golpe final en "Adams". Al sumar campanas con distinta duración, igualar largos (error de broadcast en numpy).

## Short de fantasía "¿Y si Mbappé fuera rey de Francia?" (45 s, 24 planos, 7 sets)
- Whisper escribe mal los nombres propios ("Kilian en Vape"): corregir las palabras en timeline.json y pasar años/números a cifras ("1789", "7-0") para los subtítulos.
- Los sets van separados cientos de metros en X: ojo con los planos largos que miran a lo largo del eje, porque al fondo aparece otro set (el atardecer mostraba la calle de París). Hay que cerrar el horizonte con colinas o mirar hacia el otro lado.
- Antes de un plano lateral, revisar que no haya filas de árboles entre la cámara y el personaje. En vertical 9:16 el campo horizontal es chico (~16° a cada lado con fov 54).
- Personajes nuevos: corona, bicornio, tricornio, gorro frigio, peluca empolvada, pelo rapado y capa real con armiño. Las siluetas a contraluz salen con tinte casi negro en material.color.
- Para un personaje real se usa una caricatura (rasgos generales, sin la cara real) y se marca "FICCIÓN" al final.
