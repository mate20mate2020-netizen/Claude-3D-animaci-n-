"""Música y efectos del clip de Pisa (generados por código), sincronizados con audio_pisa/timeline.json."""
import json, sys, wave, re
import numpy as np
SR = 48000
tl = json.load(open(sys.argv[1])); out = sys.argv[2]
L = {l['id']: l for l in tl['lines']}; DUR = tl['duration']
T = lambda i: L[i]['start']; E = lambda i: L[i]['end']
def wd(i, w): return next(x['s'] for x in L[i]['words'] if re.sub(r'[¡¿.,!?:]', '', x['w']).lower().startswith(w))
# mismos cortes que src/pisa.js
C1, C2, C3, C4, C5, C6 = wd('n1', 'solo') - 0.35, T('b1') - 0.04, T('n2') - 0.06, T('n3') - 0.02, T('n4') - 0.12, E('n4') + 0.12
abajo = wd('n4', 'abajo'); tFall, tImp = abajo - 0.32, abajo + 0.12; torcer = wd('n1', 'torcer')
N = int(DUR * SR); rng = np.random.default_rng(11); t = np.arange(N) / SR
def env(n, a, d, s=0.0):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); e[na:] = np.exp(-np.arange(n - na) / (d * SR)) * (1 - s) + s; return e
def place(buf, sig, at, g=1.0):
    i = int(at * SR); j = min(len(buf), i + len(sig))
    if i < 0: sig = sig[-i:]; i = 0
    if i < len(buf): buf[i:j] += sig[:j - i] * g
def lp(x, k):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc += k * (x[i] - acc); y[i] = acc
    return y
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
def tone(f, d, a=0.004, dec=0.2, harm=(1, 0.4, 0.15)):
    n = int(d * SR); tt = np.arange(n) / SR; return sum(h * np.sin(2*np.pi*f*(k+1)*tt) for k, h in enumerate(harm)) * env(n, a, dec)
music = np.zeros(N)
# 1) mandolina con trémolo (re dórico) hasta el "¿y si...?"
beat = 60 / 112; prog = [(50, [62, 65, 69, 72]), (48, [60, 64, 67, 72]), (46, [58, 62, 65, 70]), (48, [60, 64, 67, 71])]
x, k = 0.0, 0
while x < C5 - 0.1:
    root, ch = prog[(k // 8) % 4]; m = ch[[0, 2, 1, 3, 2, 1, 0, 2][k % 8]]
    for r in range(3): place(music, tone(mid(m), 0.12, dec=0.05), x + r * beat / 6, 0.09)  # trémolo
    if k % 4 == 0: place(music, tone(mid(root - 12), beat * 2, dec=0.4, harm=(1, 0.3)), x, 0.3)
    x += beat / 2; k += 1
# 2) "¿y si...?": dron grave de suspenso
n = int((tImp - C5) * SR); tt = np.arange(n) / SR
drone = (np.sin(2*np.pi*55*tt) + 0.5*np.sin(2*np.pi*82.4*tt) + 0.3*np.sin(2*np.pi*110*tt*(1 + tt*0.05))) * np.minimum(1, tt / 0.2)
place(music, drone, C5, 0.25)
# 3) presente: acorde mayor luminoso + campanita
n = int((DUR - C6) * SR); tt = np.arange(n) / SR
pad = sum(np.sin(2*np.pi*mid(m)*tt) for m in [62, 66, 69, 74]) / 4 * np.minimum(1, tt / 0.15) * np.minimum(1, (DUR - C6 - tt) / 0.3)
place(music, pad, C6, 0.3)
for i, m in enumerate([86, 90, 93]): place(music, tone(mid(m), 0.8, dec=0.3, harm=(1, 0.2)), C6 + 0.05 + i * 0.09, 0.1)
music = np.convolve(music, np.r_[1, np.zeros(int(0.11 * SR)), 0.3, np.zeros(int(0.15 * SR)), 0.12], mode='full')[:N]
sfx = np.zeros(N)
def whoosh(d, k0=0.01, k1=0.15):
    n = int(d * SR); x = rng.standard_normal(n); cut = np.linspace(k0, k1, n); y = np.zeros(n); acc = 0.0
    for i in range(n): acc += cut[i] * (x[i] - acc); y[i] = acc
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2 * 3
place(sfx, whoosh(0.45), C1 - 0.25, 0.2); place(sfx, whoosh(0.45), C2 - 0.25, 0.2)
for c in [C3, C5]: place(sfx, whoosh(0.6, 0.02, 0.25), c - 0.32, 0.5)
place(sfx, whoosh(0.7, 0.2, 0.01), C4 - 0.4, 0.5)  # zambullida
n = int(0.5 * SR); tt = np.arange(n) / SR; place(sfx, np.sin(2*np.pi*(70*np.exp(-tt*5))*tt) * env(n, 0.002, 0.15), C4, 0.5)
# crujido de piedra al torcerse
n = int(1.0 * SR); tt = np.arange(n) / SR
creak = np.sign(np.sin(2*np.pi*(38 + 14*np.sin(2*np.pi*3*tt))*tt)) * (0.5 + 0.5*np.sin(2*np.pi*23*tt)) ; creak = lp(creak + 0.3*rng.standard_normal(n), 0.08) * env(n, 0.05, 0.4)
place(sfx, creak, torcer - 0.05, 0.5)
place(sfx, lp(rng.standard_normal(int(0.6 * SR)), 0.05) * env(int(0.6 * SR), 0.01, 0.2) * 2, torcer, 0.35)
# "ding" por piso (solo, tres, pisos)
for i, w in enumerate(['solo', 'tres', 'pisos']): place(sfx, tone(mid(79 + i * 4), 0.5, dec=0.12, harm=(1, 0.3)), wd('n1', w), 0.12)
# reloj acelerado del time-lapse
x = C3 + 0.1; step = 0.14
while x < C4 - 0.1: place(sfx, tone(2400, 0.03, dec=0.006, harm=(1,)), x, 0.12); x += step; step = max(0.045, step * 0.9)
# pisos que aparecen de golpe en el "¿y si...?"
for i in range(5): place(sfx, tone(mid(60 + i * 2), 0.18, dec=0.05, harm=(1, 0.5, 0.3)) + lp(rng.standard_normal(int(0.18 * SR)), 0.2) * env(int(0.18 * SR), 0.002, 0.03), C5 + 0.2 + i * 0.18, 0.25)
# caída: silbido que sube y golpe enorme
n = int((tImp - tFall) * SR); tt = np.arange(n) / SR; place(sfx, lp(rng.standard_normal(n), 0.05) * np.linspace(0.2, 1, n) ** 2 * 3, tFall, 0.4)
n = int(2.2 * SR); tt = np.arange(n) / SR
boom = np.sin(2*np.pi*(48*np.exp(-tt*1.6))*tt) * env(n, 0.003, 0.7) + lp(rng.standard_normal(n), 0.04) * env(n, 0.002, 0.35) * 3
place(sfx, boom, tImp, 0.9)
# presente: pájaros y murmullo de turistas
for i in range(5):
    n = int(0.12 * SR); tt = np.arange(n) / SR; f = 3200 + 600 * np.sin(2*np.pi*14*tt); place(sfx, np.sin(2*np.pi*np.cumsum(f)/SR) * env(n, 0.01, 0.05), C6 + 0.3 + i * 0.17 + (i % 2) * 0.05, 0.05)
sfx += lp(rng.standard_normal(N), 0.004) * (1 + 0.5*np.sin(2*np.pi*0.2*t)) * 0.3
duck = np.ones(N); duck[int((tImp - 0.05) * SR):int(C6 * SR)] = 0.3
mix = music * 0.8 * duck + sfx; mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.5
with wave.open(out, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print('ok', DUR)
