"""Música y efectos de la prueba "La tormenta de 1859" (todo sintetizado), alineados con audio_torm/timeline.json.
Uso: python3 tools/sound_torm.py audio_torm/timeline.json audio_torm/bed.wav"""
import json, sys, wave, re
import numpy as np
SR = 48000
tl = json.load(open(sys.argv[1])); out = sys.argv[2]
L = {l['id']: l for l in tl['lines']}; DUR = tl['duration']
def wd(i, w, nth=0): return [x['s'] for x in L[i]['words'] if re.sub(r'[¡¿.,!?:]', '', x['w']).lower().startswith(w)][nth]
# mismos tiempos que src/tormenta.js
tDes, tBat, tSolo, tEsc = wd('l01', 'desconect'), wd('l01', 'batería'), wd('l02', 'solo'), wd('l02', 'siguió')
tTorm, tCon, tCar = wd('l03', 'tormenta'), wd('l03', 'con'), wd('l03', 'caribe')
tYank = tDes + 0.3
S = dict(inside=wd('l01', 'un') - 0.06, tele=L['l02']['start'] - 0.08, face=tSolo - 0.05, sky=L['l03']['start'] - 0.1, sun=wd('l03', 'una') - 0.06, carib=tCon - 0.06)

N = int(DUR * SR); rng = np.random.default_rng(1859); t = np.arange(N) / SR
def env(n, a, d, s=0.0):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); e[na:] = np.exp(-np.arange(n - na) / (d * SR)) * (1 - s) + s; return e
def place(buf, sig, at, g=1.0):
    i = int(at * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(len(buf), i + len(sig))
    if i < len(buf): buf[i:j] += sig[:j - i] * g
def lp(x, k):
    n = int(min(len(x), 6 / k)) + 1; h = k * (1 - k) ** np.arange(n)
    m = 1 << int(np.ceil(np.log2(len(x) + n))); return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:len(x)]
hp = lambda x, k: x - lp(x, k)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
ramp = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
def whoosh(d, k0=0.01, k1=0.15, g=1.0):
    n = int(d * SR); xx = rng.standard_normal(n); seg = 8; y = np.zeros(n)
    for s in range(seg):
        a2, b2 = s * n // seg, (s + 1) * n // seg; y[a2:b2] = lp(xx[a2:b2], k0 + (k1 - k0) * s / seg)
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2 * 3 * g
def boom(d=1.6, f0=46, g=1.0):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (f0 * np.exp(-tt * 1.4)) * tt) * env(n, 0.002, 0.5) + lp(rng.standard_normal(n), 0.05) * env(n, 0.001, 0.3) * 3 + rng.standard_normal(n) * env(n, 0.0005, 0.02) * 0.6) * g

# ---------- música: pad misterioso en la menor + campanitas, luego sube a "tormenta"
music = np.zeros(N)
def pad(ms, at, d, g=1.0):
    n = int(d * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        for det in (-0.12, 0.0, 0.12):  # tres osciladores desafinados = coro
            f = mid(m + det); s += np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)
    e = np.minimum(1, tt / 0.8) * np.minimum(1, (d - tt) / 0.6)
    place(music, lp(s, 0.15) * e, at, 0.022 * g)
def bell(m, at, g=1.0):
    n = int(1.6 * SR); tt = np.arange(n) / SR; f = mid(m)
    s = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 3)) * env(n, 0.002, 0.5)
    place(music, s, at, 0.05 * g)
pad([45, 52, 57, 60], 0, S['tele'] + 0.4, 0.9)          # Am
pad([44, 52, 56, 59], S['tele'] - 0.2, S['sky'] - S['tele'] + 0.5, 1.0)  # E (tensión)
pad([41, 48, 57, 60, 65], S['sky'] - 0.1, S['carib'] - S['sky'] + 0.3, 1.4)  # F mayor 7 (apertura del cielo)
pad([45, 52, 57, 61, 64], S['carib'] - 0.2, DUR - S['carib'] + 0.2, 1.3)  # A mayor (asombro)
arp = [69, 72, 76, 72, 71, 68, 64, 68]
x = 0.15; k = 0
while x < S['sky']:
    bell(arp[k % 8] + (0 if x < S['tele'] else -1 if arp[k % 8] == 72 else 0), x, 0.8 if x < tDes else 0.6); x += 0.36; k += 1
for i, m in enumerate([76, 81, 84, 88, 93]): bell(m, S['sky'] + 0.05 + i * 0.12, 0.9)  # cascada al ver la aurora
for i, m in enumerate([73, 76, 81, 85]): bell(m, S['carib'] + 0.1 + i * 0.16, 0.7)
# riser hacia la tormenta solar
n = int((S['sun'] - S['sky'] + 0.1) * SR); tt = np.arange(n) / SR
place(music, np.sin(2 * np.pi * np.cumsum(np.linspace(110, 330, n)) / SR) * np.linspace(0, 1, n) ** 2 * 0.05, S['sky'], 1.0)

# ---------- efectos
sfx = np.zeros(N)
# noche: grillos + viento suave (exterior y adentro más bajo); en el espacio, nada
cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > 0.3) * (np.sin(2 * np.pi * 1.7 * t) > -0.2)
cr2 = np.sin(2 * np.pi * 4700 * t + 1) * (np.sin(2 * np.pi * 31 * t + 2) > 0.4) * (np.sin(2 * np.pi * 1.3 * t + 1) > 0.1)
night = np.where(t < S['inside'], 1.0, np.where(t < S['sky'], 0.35, np.where(t < S['sun'], 1.0, 0)))
night = lp(night, 0.0005)
sfx += (cr * 0.012 + cr2 * 0.009) * night + lp(rng.standard_normal(N), 0.004) * 0.05 * night
# el tirón del cable: chispazo crepitante + golpe
n = int(0.5 * SR); crack = hp(rng.standard_normal(n), 0.3) * (rng.random(n) < 0.08) * env(n, 0.0005, 0.12) * 2.5
place(sfx, crack, tYank, 0.5); place(sfx, boom(0.5, 90, 0.5), tYank, 0.35)
n = int(0.25 * SR); place(sfx, hp(rng.standard_normal(n), 0.2) * env(n, 0.001, 0.06), tYank - 0.02, 0.25)  # "zip" del cable
# zumbido eléctrico + clics del registrador mientras escribe solo
writing = np.clip((t - tEsc) / 0.4, 0, 1) * (1 - ramp(t, S['sky'] + 0.6, S['sky'] + 1.2))
tick = ((np.sin(t * 38) + np.sin(t * 23.7 + 1)) > 0.6).astype(float)
edges = np.where(np.diff(tick) > 0)[0]
for e in edges:
    w = writing[e]
    if w > 0.05:
        n = int(0.03 * SR); place(sfx, (hp(rng.standard_normal(n), 0.4) + np.sin(2 * np.pi * 2400 * np.arange(n) / SR)) * env(n, 0.0003, 0.006), e / SR, 0.3 * w)
hum = (np.sin(2 * np.pi * 120 * t) + 0.5 * np.sign(np.sin(2 * np.pi * 60 * t)) * 0.3) * writing
sfx += lp(hum, 0.1) * 0.03
# arcos eléctricos: chasquidos aleatorios
for y in np.arange(tEsc + 0.2, S['sky'], 0.23):
    n = int(0.08 * SR); place(sfx, hp(rng.standard_normal(n), 0.3) * env(n, 0.0005, 0.02), y + rng.random() * 0.1, 0.18)
# susto en "solo": golpe de orquesta grave
place(sfx, boom(1.2, 60, 0.7), S['face'], 0.35)
# transiciones
place(sfx, whoosh(0.45, 0.01, 0.2), S['sky'] - 0.22, 0.25)
place(sfx, whoosh(0.45, 0.01, 0.2), S['carib'] - 0.22, 0.25)
n = int(0.3 * SR); place(sfx, hp(rng.standard_normal(n), 0.1) * env(n, 0.001, 0.07), S['sun'], 0.3)  # flash
for k in ('inside', 'tele', 'face'):
    n = int(0.05 * SR); place(sfx, lp(rng.standard_normal(n), 0.3) * env(n, 0.001, 0.015), S[k], 0.15)
# tormenta solar: rumor grave largo + crepitar del plasma
place(sfx, boom(2.4, 38, 1.3), tTorm - 0.05, 0.7)
n = int((S['carib'] - S['sun']) * SR); rumble = lp(rng.standard_normal(n), 0.002) * 6 * env(n, 0.1, 1.2, 0.4)
place(sfx, rumble, S['sun'], 0.4)
# brillo de la aurora (shimmer)
sh = sum(np.sin(2 * np.pi * f * t + p) for f, p in [(1760, 0), (2217, 1), (2637, 2), (3520, 3)]) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.1 * t))
sfx += sh * 0.006 * (ramp(t, S['sky'] - 0.1, S['sky'] + 0.5) * (t < S['sun']) + ramp(t, S['carib'], S['carib'] + 0.5))
# Caribe: olas
wv = lp(rng.standard_normal(N), 0.02) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.35 * t) ** 2) * ramp(t, S['carib'], S['carib'] + 0.3)
sfx += wv * 0.25
# fade-out final
fade = 1 - ramp(t, DUR - 0.6, DUR)
mix = (music + sfx) * fade; mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.5
with wave.open(out, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print('ok', DUR)
