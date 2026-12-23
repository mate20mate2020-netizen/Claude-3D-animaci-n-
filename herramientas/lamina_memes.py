# Lámina con los vecinos meme:  python3 ../herramientas/lamina_memes.py <carpeta de fotos> <salida.jpg>   (desde town-story-engine)
import sys
from PIL import Image, ImageDraw, ImageFont
N = [("esqueleto", "ENERO", "Esqueleto"), ("punch", "FEBRERO", "Punch"), ("estres", "MARZO", "Medidor de estrés"), ("saxofon", "ABRIL", "Saxofón"),
     ("folk", "MAYO", "Gato Folk Valley"), ("glorp", "JUNIO", "Alcalde Glorp"), ("jimothy", "JULIO", "Jimothy"), ("bebe", "AGOSTO", "Acabo de nacer"),
     ("chile", "SEPTIEMBRE", "Vecino de Chile"), ("aplauso", "OCTUBRE", "Gato que aplaude"), ("huss", "NOVIEMBRE", "Huss"), ("patryk", "DICIEMBRE", "Patryk, el conejo")]
F = lambda s: ImageFont.truetype("assets/fonts/Montserrat-900.ttf", s)
ims = [Image.open(f"{sys.argv[1]}/{n}.png").convert("RGB") for n, _, _ in N]
w, h = ims[0].size
s = Image.new("RGB", (3 * w, 4 * h))
d = ImageDraw.Draw(s)
for i, (m, (_, mes, nom)) in enumerate(zip(ims, N)):
    x, y = i % 3 * w, i // 3 * h
    s.paste(m, (x, y))
    d.text((x + 22, y + 18), mes, font=F(34), fill="#ffe14d", stroke_width=5, stroke_fill="#111")
    d.text((x + w / 2, y + h - 40), nom, font=F(42), fill="white", stroke_width=6, stroke_fill="#111", anchor="mm")
s.save(sys.argv[2], quality=92)
