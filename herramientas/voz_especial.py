"""Une las escenas del especial, pone cada frase de la voz en su lugar (bajando los efectos mientras habla) y quema los subtítulos.
Uso (desde town-story-engine): python3 ../herramientas/voz_especial.py <voz.mp3> <palabras_whisper.json> <salida.mp4> <escena1.mp4> <escena2.mp4> ..."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, "bounce/tools")
import post

voz, wj, out, *ESC = sys.argv[1:]
SR, FPS = 48000, 24
# escena, segundo dentro de la escena, desde, hasta (en el mp3), velocidad, quién, texto (una palabra por palabra del mp3)
F = [(0, 0.33, 0.0, 2.87, 1.0, "pacu", "En este pueblo celebramos el Año Nuevo", 3),
     (1, 0.02, 0.0, 0.74, 1.2, "pueblo", "Cinco"), (1, 0.60, 1.06, 1.62, 1.0, "pueblo", "Cuatro"), (1, 1.18, 1.92, 2.43, 1.0, "pueblo", "Tres"), (1, 1.77, 2.75, 3.32, 1.0, "pueblo", "Dos"),
     (1, 7.60, 3.57, 4.00, 1.0, "pacu", ""), (1, 8.0, 4.24, 6.27, 1.0, "pacu", "¿Se comió el Año Nuevo?"), (1, 10.05, 6.86, 9.90, 1.08, "pacu", "Y el reloj se quedó trabado a las 11:59"),
     (1, 17.9, 10.27, 12.17, 1.0, "pacu", "Devolvé el Año Nuevo"),
     (2, 0.08, 12.49, 15.57, 1.1, "bestia", "Comandante tráeme a Pacu"), (2, 5.0, 16.15, 17.92, 1.0, "pacu", "Y este tomate quién es"), (2, 8.33, 18.47, 19.71, 1.0, "pacu", ""),
     (2, 9.42, 20.22, 22.55, 1.15, "vecino", "Por fin una noche tranquila"), (2, 13.5, 22.91, 24.70, 1.0, "vecino", "Mi casa no"),
     (3, 1.2, 25.12, 26.50, 1.0, "pacu", "Ya no puedo más"), (3, 4.6, 26.96, 29.10, 1.0, "pueblo", "Levantate Pacu no estás solo"),
     (4, 0.0, 29.95, 31.03, 1.0, "rojo", "Uno menos"), (4, 1.65, 31.65, 32.46, 1.0, "pacu", "Ya te ibas"), (4, 13.65, 32.95, 34.86, 1.2, "pacu", "Ahora sí me enojé"),
     (4, 21.7, 35.30, 37.11, 1.1, "vecino", "Listo quedó como nueva"), (4, 23.6, 37.38, 39.62, 1.15, "vecino", "Otra vez nooo"), (4, 28.75, 40.02, 40.90, 1.0, "pacu", "Uno menos"),
     # escenas 5 y 6: "tramo:segundos" (los tiempos de cada tramo salen de <escena>.mp4.json); un 2 al final = voz2.mp3
     (5, "31:0.25", 41.30, 41.98, 1.0, "bestia", "Basta"), (5, "31:0.98", 42.04, 43.50, 1.0, "bestia", "Ahora me enojé yo"), (5, "33:0.1", 43.94, 45.29, 1.0, "pacu", "Es gigante"), (5, "33:1.5", 45.32, 46.62, 1.0, "pacu", "Yo solo no puedo"),
     (5, "33:3.0", 47.00, 48.54, 1.05, "pueblo", "Y quién dijo que estás solo"), (5, "p1:0.45", 49.04, 50.38, 1.0, "pacu", "Se abrió un portal"), (5, "p2:0.25", 50.80, 51.80, 1.0, "pacu", "Después otro"),
     (5, "37:0.0", 52.00, 53.78, 1.1, "pacu", "Y después diez"), (5, "37:2.1", 54.04, 56.16, 1.0, "pacu", "Vinieron todos los memes del año"), (5, "39:0.1", 56.31, 57.88, 1.0, "pacu", "No puede ser"),
     (5, "40:0.3", 58.16, 60.84, 1.0, "pacu", "El Diez y el Siete juntos"), (5, "41:0.3", 7.10, 8.26, 1.0, "bestia", "Ay mamá", 2), (5, "42:0.15", 0.06, 1.18, 1.0, "pacu", "Memes", 2), (5, "42:2.05", 2.22, 3.26, 1.0, "pacu", "Al ataque", 2),
     (6, "60:0.05", 4.76, 6.60, 1.0, "bestia", "Acaben con ellos", 2), (6, "51:0.3", 61.16, 63.76, 1.0, "pueblo", "Tomá Pacu te damos todo nuestro poder"), (6, "57:0.0", 64.10, 65.02, 1.0, "pacu", "Esto es"), (6, "57:1.12", 65.29, 66.55, 1.0, "pacu", "Por el Año Nuevo"),
     (6, "71:0.08", 66.80, 67.40, 1.0, "pueblo", "Tres"), (6, "71:0.70", 67.56, 68.25, 1.0, "pueblo", "Dos"), (6, "71:1.70", 68.46, 69.05, 1.0, "pueblo", "Uno"), (6, "72:0.05", 69.28, 71.02, 1.0, "pueblo", "Feliz 2027"),
     (6, "73:0.1", 71.44, 72.22, 1.0, "bestita", "Perdón"), (6, "73:0.92", 72.23, 73.86, 1.0, "bestita", "Es que tenía hambre"), (6, "74:0.3", 74.32, 75.30, 1.0, "bestita", "Hay más pan dulce"),
     (6, "75:0.1", 75.64, 79.98, 1.0, "pacu", "Dale like y suscribite antes de que se coma el 2028")]
CAPAS = {"bestita": [(1.22, 0, 1)], "pacu": [(1, 0, 1)], "vecino": [(0.84, 0, 1)], "rojo": [(0.70, 0, 1)], "bestia": [(0.70, 0, 1), (0.52, 0.01, 0.4)], "pueblo": [(1, 0, 1), (1.18, 0.03, 0.6), (0.80, 0.045, 0.7), (0.92, 0.07, 0.5)]}
FUERZA = {"bestia": 1.4, "pueblo": 1.1}


def leer(p, *a):
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *a, "-i", p, "-vn"] + FL + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).astype(float)


def nivel(x):                                                            # volumen de la parte hablada
    n = SR // 50; r = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)); return np.sqrt((r[r > r.max() * 0.15] ** 2).mean())


FL = []
ini, efectos = [0.0], []
for p in ESC:
    n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True, check=True).stdout.strip().strip(","))
    a = leer(p); m = round(n / FPS * SR); efectos.append(np.pad(a[:m], (0, max(0, m - len(a))))); ini.append(ini[-1] + n / FPS)
fx = np.concatenate(efectos); N = len(fx); habla, baja = np.zeros(N + SR * 3), np.zeros(N + SR * 3)
W = json.load(open(wj)); caps = []
DE = {}; CERO = os.path.basename(ESC[0]).startswith("0")                # si la primera escena es 0.mp4 (la apertura), todo corre un lugar
for e, s, a, b, v, q, txt, *dos in F:
    if e == 0 and not CERO: continue
    e += CERO
    if e > len(ESC): continue
    vz, WW = (voz.replace("voz.mp3", f"voz{dos[0]}.mp3"), json.load(open(wj.replace("w.json", f"w{dos[0]}.json")))) if dos else (voz, W)
    if isinstance(s, str):
        if e not in DE: DE[e] = json.load(open(ESC[e - 1] + ".json"))
        s = DE[e][s.split(":")[0]] + float(s.split(":")[1])
    s += ini[e - 1]; k0 = int(s * SR)
    for tono, dt, g in CAPAS[q]:
        FL = ["-af", f"highpass=f=70,rubberband=tempo={v}:pitch={tono}:formant=shifted,acompressor=threshold=0.1:ratio=3:attack=5:release=120"]
        x = leer(vz, "-ss", str(a), "-to", str(b)); x = x / nivel(x) * 0.23 * g * FUERZA.get(q, 1) / np.sqrt(sum(c[2] ** 2 for c in CAPAS[q])) ** 0.5
        r = int(0.012 * SR); x[:r] *= np.linspace(0, 1, r); x[-r:] *= np.linspace(1, 0, r); k = k0 + int(dt * SR); habla[k:k + len(x)] += x
    baja[max(0, k0 - 1200):k0 + int((b - a) / v * SR)] = 1
    ws, t = [w for w in WW if a - 0.05 <= (w["s"] + w["e"]) / 2 <= b + 0.05], txt.split()
    if not t: continue
    if len(ws) == len(t): ts = [max(a, w["s"]) for w in ws]
    else:
        print("reparto por largo:", txt, "|", [w["w"] for w in ws]); L = np.cumsum([0] + [len(w) + 1 for w in t]); ts = [a + 0.05 + (b - a - 0.1) * x / L[-1] for x in L[:-1]]
    ts = [s + (x - a) / v for x in ts] + [s + (b - a) / v + 0.08]
    caps += [[ts[i], ts[i + 1], w.strip("¿?¡!.,").lower(), "word"] for i, w in enumerate(t)]
    print(f"{s:6.2f} a {s + (b - a) / v:6.2f}  {q:7s} {txt}")
n = int(0.05 * SR); baja = np.convolve(baja, np.ones(n) / n, "same")
mix = fx * (1 - 0.68 * baja[:N]) + habla[:N]; mix = np.tanh(mix * 1.05) / np.tanh(1.05) * 0.78
print("voz/efectos mientras habla (dB):", round(20 * np.log10(np.sqrt((habla[:N][baja[:N] > .9] ** 2).mean()) / np.sqrt(((fx * 0.32)[baja[:N] > .9] ** 2).mean())), 1))
raw = out + ".f32"; mix.astype(np.float32).tofile(raw)
W0, H0 = 1080, 1920
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W0}x{H0}", "-r", str(FPS), "-i", "pipe:0", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw,
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
i = 0
for p in ESC:
    dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while len(b := dec.stdout.read(W0 * H0 * 3)) == W0 * H0 * 3:
        t = i / FPS; live = [c for c in caps if c[0] <= t + 1e-6 < c[1]]
        if live:
            im = Image.frombytes("RGB", (W0, H0), b).convert("RGBA"); post._draw_caps(im, live, t, FPS); b = im.convert("RGB").tobytes()
        enc.stdin.write(b); i += 1
enc.stdin.close(); enc.wait(); os.remove(raw); print("listo", i, "cuadros", round(i / FPS, 2), "s")
