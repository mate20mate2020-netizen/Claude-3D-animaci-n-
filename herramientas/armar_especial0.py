"""Montaje de la apertura del especial (la cámara baja al pueblo y Pacu saluda; sin voz). Uso: python3 armar_especial0.py <carpeta de coreo_especial0.py> <assets/sfx> <0.mp4>"""
import os
_t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "armar_especial.py"), encoding="utf8").read()
_a, _b = _t.split("\nfor f in (0, 14, 28, 42, 56): pon(tic()")
exec(_a.replace('TRAMOS = ["1", "2", "3", "4", "5", "6a", "6b", "7", "8"]', 'TRAMOS = ["01", "02"]'))
pon(gente(N / SR + 0.4, 450, 3400), "01", 0, 0.5); pon(gente(N / SR + 0.4, 250, 1500), "01", 0, 0.3)
pon(ruido(1.6, 150, 1100, lambda u: np.sin(np.pi * u) ** 1.5), "01", 0, 0.45)                       # la cámara que baja
for t_, f in (("01", 0), ("01", 5), ("01", 13), ("01", 21), ("01", 28), ("02", 6), ("02", 20)):
    pon(fiu(0.3, 900, 4200), t_, f, 0.28); pon(explota(1.2), t_, f + 8, 0.6); pon(ruido(0.8, 3000, 9500, lambda u: (1 - u) * (rng.random(len(u)) > 0.97)), t_, f + 11, 0.6)
exec("mix = np.tanh(mix * 0.85)" + _b.split("mix = np.tanh(mix * 0.85)")[1].replace(".max() * 0.8 * 32767", ".max() * 0.5 * 32767").replace("; j = int(0.3 * SR); mix[-j:] *= np.linspace(1, 0, j)", ""))
