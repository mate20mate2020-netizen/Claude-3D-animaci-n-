# captions.json del Short de Año Nuevo: palabras de la voz + lo que dicen los memes en las pausas. Uso: python3 subtitulos_memes.py <clip>
import json
import sys

c = sys.argv[1]
t, ins = json.load(open(c + "/timings.json")), json.load(open(c + "/inserts.json"))
DICHO = {"glorp": "Muchachos .66 repitan .94 conmigo 1.22 no 1.84 hay 1.94 que 2.06 pegarle 2.18 a 2.66 la 2.7 mesa 2.82 por 3.22 qué 3.38 no 3.48 puedo 3.58 . 4.1",
         "morty": "estilo .55 porta 1.08 en 1.36 la 1.54 suela 1.62", "huss": "huss 0 huss .3 huss .62 . 1.1", "petrik": "¡Petrik! 0 . 1.2",
         "tranqui": "tranquilo 0 . 1.1 la 1.24 mesa 1.5 tiene 1.68 sentimientos 1.9"}
W = [[a, b, w] for w, (a, b) in zip(t["words"], t["times"])]
for k, (a, n) in ins.items():
    W.append([a - 0.02, a - 0.01, "."])                              # "." = pantalla sin subtítulo
    q = DICHO.get(k, "").split()
    W += [[a + float(q[i + 1]), a + float(q[i + 1]) + 0.1, q[i]] for i in range(0, len(q), 2)]
    W.append([a + n - 0.1, a + n - 0.09, "."])
W.sort(key=lambda x: x[0])
out = [w for i, w in enumerate(W) if w[2] != "." or i + 1 == len(W) or W[i + 1][0] - w[0] > 0.05]
json.dump(dict(words=[w[2] for w in out], times=[w[:2] for w in out], duration=t["duration"]), open(c + "/captions.json", "w", encoding="utf8"), ensure_ascii=False)
for k, (a, n) in ins.items():
    print(k, [(w[2], round(w[0] - a, 2)) for w in out if a - 0.5 < w[0] < a + n + 0.4])
