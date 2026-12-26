"""Montaje del acto 6: batalla, despertar arcoíris, pelea contra la bestia, regreso del 2027 y cena (sin voces).
Uso: python3 armar_especial6.py <carpeta> <assets/sfx> <salida.mp4>   (la carpeta junta los tramos de coreo_especial6.py y coreo_despertar.py)"""
import os, json as _js
_d = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "armar_despertar.py"), encoding="utf8").read()
cab, res = _d.split('TRAMOS = ["51"'); defs = "def ambiente(im, t, f):\n    a = np.asarray(_amb" + res.split("def ambiente(im, t, f):\n    a = np.asarray(_amb")[1].split("\nexec(medio")[0]
mont = "exec(medio" + res.split("\nexec(medio")[1].split("\n\n\npon(fuego")[0]
exec(cab)
PELEA = ("55", "56", "57", "58")
TRAMOS = ["60", "61", "62", "63", "64", "65", "66", "51", "52", "53", "54", *PELEA, "71", "72", "73", "74", "75"]
CORTE, CENTRO = {}, {t: (0.5, 0.5) for t in TRAMOS}
CENTRO.update({"58": (0.5, 0.36), "56": (0.5, 0.42), "63": (0.62, 0.55), "64": (0.7, 0.55)})
FX = {("61", 20): (["blanco"], 1), ("61", 21): (None, 3), ("62", 20): (None, 2), ("63", 26): (["tinta", "blanco"], 2), ("63", 27): (None, 3), ("64", 11): (["tinta", "blanco"], 2), ("64", 12): (None, 2), ("66", 10): (["blanco"], 1), ("66", 11): (None, 2),
      ("52", 15): (["blanco"], 1), ("53", 25): (["bn", "nb", "iris", "bn", "blanco"], 5), ("54", 0): (["blanco", "nb", "iris"], 3), ("54", 1): (None, 2),
      ("55", 14): (["bn", "nb"], 2), ("55", 15): (None, 2), ("56", 5): (["bn"], 1), ("56", 23): (["nb"], 1), ("56", 41): (["bn", "nb"], 2), ("58", 9): (["blanco", "bn", "nb", "iris", "bn", "iris"], 6), ("58", 10): (None, 3), ("58", 11): (None, 2), ("72", 0): (["blanco"], 1)}
GOLPES = {"61": (20, 25, 30, 35, 40, 45), "62": (8, 14, 20), "63": (26,), "64": (11,), "65": (7, 13, 19, 25), "66": (10,), "52": (15,), "53": (25,), "54": (0, 13), "55": (14,), "56": (5, 11, 17, 23, 29, 35, 41), "57": (), "58": (9, 28, 39), "71": (3, 18, 42), "72": (0,)}
exec("def ambiente" + acto2.split("\ndef ambiente")[1].split("\nexec(medio)")[0])
_amb = ambiente
exec(defs.replace('GOLPES["55"]', 'GOLPES[t]').replace('if t == "55" else 0', 'if t in PELEA else 0'))
exec(mont)

pon(fuego(dura(("60", 0), ("52", 0))), "60", 0, 0.13)
pon(rugido(1.7, 55), "60", 0, 0.8); pon(gente(1.7, 300, 1800), "60", 0, 0.12)
for f in range(3, 40, 3): pon(bicho(), "60", f, 0.16)
# la batalla
pon(gente(dura(("61", 0), ("51", 0)), 400, 2800), "61", 0, 0.16)
for f in range(0, 20, 2): pon(ruido(0.09, 120, 1400, lambda u: (1 - u) ** 2), "61", f, 0.45)
pon(coro(2.2, 146.8), "61", 0, 0.35); pon(explota(1.8), "61", 20, 1.1); pon(bum(1.8, 130, 24, 2), "61", 20, 1.2); pon(piedritas(1.2), "61", 24, 0.4)
for i in range(1, 6): pon(pina(i), "61", 20 + 5 * i, 0.7); pon(bicho(0.35), "61", 21 + 5 * i, 0.35)
for i, f in enumerate((8, 14, 20)): pon(fiu(0.22, 500, 2600), "62", f - 4, 0.5); pon(madera((196, 196, 294)[i], 0.5), "62", f, 1.2); pon(bum(0.8, 120, 40, 5), "62", f, 0.8 + 0.1 * i); pon(bicho(0.4), "62", f + 1, 0.35)
for f in (7, 13): pon(wav("hit_soft_light_1"), "63", f, 0.8); pon(bicho(0.25), "63", f + 1, 0.3)
pon(bicho(0.6), "63", 17, 0.35); pon(pina(2), "63", 26, 1.2); pon(explota(1.6), "63", 26, 1.0); pon(bum(1.8, 140, 24, 2), "63", 26, 1.2); pon(fiu(0.6, 500, 3600), "63", 29, 0.6)
pon(fiu(0.25, 500, 2600), "64", 6, 0.6); pon(madera(330, 0.6), "64", 11, 1.4); pon(bum(1.0, 150, 45, 5), "64", 11, 1.1); t = T(0.6); pon(np.sin(2 * np.pi * np.cumsum(260 + 90 * np.sin(2 * np.pi * 13 * t)) / SR) * np.exp(-t * 5), "64", 13, 0.4)
for n, f in enumerate((7, 13, 19, 25)): pon(pop(520 if n % 2 else 390), "65", f - 1, 0.9); pon(bum(0.6, 130, 45, 7), "65", f, 0.9); pon(bicho(0.18), "65", f, 0.3)
pon(wav("punch_0"), "66", 10, 1.0); pon(bum(1.0, 150, 40, 4), "66", 10, 1.0); pon(explota(1.0), "66", 10, 0.7); pon(fiu(0.7, 500, 3800), "66", 11, 0.6)
for i in range(7): pon(madera(240 + 40 * i, 0.3), "66", 13 + 2 * i, 0.8); pon(bicho(0.3), "66", 14 + 2 * i, 0.25)
pon(gente(1.0, 500, 3400), "66", 26, 0.35)
# el despertar: los mismos sonidos de armar_despertar
exec("for i, f in enumerate((4, 9, 12" + res.split("for i, f in enumerate((4, 9, 12")[1].split("pon(zumba(dura(")[0])
pon(zumba(dura(("54", 0), ("58", 60))), "54", 1, 0.30); pon(coro(2.9, 146.8), "54", 0, 0.6); pon(bum(1.6, 60, 28, 1.2), "54", 13, 0.8)
for f in range(6, 70, 9): pon(ruido(0.11, 2500, 9000, lambda u: (1 - u) * (rng.random(len(u)) > 0.6)), "54", f, 0.3)
# contra la bestia
pon(rugido(1.2, 58), "55", 0, 0.8); pon(fiu(0.4, 200, 1500), "55", 9, 0.8); pon(explota(1.8), "55", 14, 1.1); pon(bum(1.8, 110, 24, 2), "55", 14, 1.2); pon(piedritas(1.4), "55", 18, 0.5); pon(fiu(0.5, 600, 5200), "55", 17, 0.7)
for i, f in enumerate((5, 11, 17, 23, 29, 35, 41)): pon(fiu(0.2, 600, 4400), "56", f - 3, 0.5); pon(pina(i % 3), "56", f, 1.0 + 0.04 * i); pon(bum(0.9, 130, 34, 3.4), "56", f, 0.95); pon(explota(0.8), "56", f, 0.45)
pon(rugido(1.6, 70), "56", 6, 0.4)
pon(carga(2.2), "57", 0, 0.8); pon(coro(2.6, 196), "57", 0, 0.5); pon(campanita(1318, 1.4), "57", 12, 0.35)
pon(pina(3), "58", 9, 1.3); pon(explota(2.6), "58", 9, 1.3); pon(bum(2.6, 150, 20, 1.4), "58", 9, 1.4); pon(rugido(1.3, 90), "58", 12, 0.45); pon(fiu(0.6, 400, 5200), "58", 12, 0.6)
for i, h in enumerate((523, 659, 784, 1047)): pon(campanita(h, 1.6), "58", 14 + 3 * i, 0.4)
pon(explota(1.8), "58", 28, 0.9); pon(bum(1.8, 80, 22, 1.8), "58", 28, 1.1); pon(piedritas(1.6), "58", 30, 0.5); pon(bum(0.7, 120, 40, 6), "58", 39, 0.8)
# la cuenta y la fiesta
pon(fuego(dura(("71", 0), ("72", 0))), "71", 0, 0.08); pon(gente(dura(("71", 0), ("72", 0)), 400, 3000), "71", 0, 0.28)
for i, f in enumerate((3, 18, 42)): pon(campanita((392, 494, 587)[i], 1.4), "71", f, 0.55); pon(bum(0.8, 90, 40, 5), "71", f, 0.7)
pon(carga(1.0), "71", 38, 0.5)
pon(gente(dura(("72", 0), ("73", 0)), 450, 3600), "72", 0, 0.42); pon(coro(3.6, 196), "72", 0, 0.4)
for i, f in enumerate((0, 5, 14, 26, 34, 44, 54, 62)): pon(fiu(0.3, 900, 4200), "72", f, 0.28); pon(explota(1.3), "72", f + 8, 0.55); pon(ruido(0.9, 3000, 9500, lambda u: (1 - u) * (rng.random(len(u)) > 0.97)), "72", f + 13, 0.6)
for i, h in enumerate((523, 659, 784, 1047, 1318)): pon(campanita(h, 1.4), "72", 2 + 3 * i, 0.35)
# la cena
for f in range(5, 56, 14): pon(wav(f"plate_{f % 5}"), "73", f, 0.18)
pon(bum(0.5, 90, 60, 8), "74", 6, 0.3); pon(pop(420), "74", 24, 0.6)
pon(wav("ui_pop_1"), "75", 41, 0.6); pon(zumba(2.2), "75", 44, 0.10)
pon(pina(1), "75", 101, 0.8); pon(bum(0.8, 130, 40, 5), "75", 101, 0.9); pon(ruido(0.35, 700, 5000, lambda u: np.repeat(rng.random(len(u) // 900 + 1), 900)[:len(u)] ** 2 * (1 - u)), "75", 101, 0.6)
i = fin; exec(final)
_js.dump({a: cuando[a, 0] / FPS for a in TRAMOS}, open(sys.argv[3] + ".json", "w"))
