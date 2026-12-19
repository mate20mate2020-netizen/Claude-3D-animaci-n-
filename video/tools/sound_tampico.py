"""Música y efectos del clip "Tampico 1914" (todo sintetizado por código), alineados con audio_tamp/timeline.json.
Uso: python3 tools/sound_tampico.py audio_tamp/timeline.json audio_tamp/bed.wav"""
import json, sys, wave, re
import numpy as np
SR = 48000
tl = json.load(open(sys.argv[1])); out = sys.argv[2]
L = {l['id']: l for l in tl['lines']}; DUR = tl['duration']
T = lambda i: L[i]['start']
def wd(i, w, nth=0): return [x['s'] for x in L[i]['words'] if re.sub(r'[¡¿.,!?:]', '', x['w']).lower().startswith(w)][nth]
lastW = lambda i: L[i]['words'][-1]['s']
# mismos cortes que src/tampico.js
S = dict(no=T('l02') - 0.1, tamp=T('l03') - 0.12, walk=T('l04') - 0.06, arrest=T('l05') - 0.08, release=T('l06') - 0.1,
         row=T('l07') - 0.1, mayo=lastW('l07') - 0.03, huerta=T('l09') - 0.1, wilson=T('l10') - 0.08, ypi=T('l11') - 0.12,
         order=T('l12') - 0.08, fleet=wd('l12', 'tomen') - 0.06, land=T('l13') - 0.08, cadets=T('l14') - 0.08, months=T('l15') - 0.1,
         mayo2=T('l16') - 0.12, salute=T('l17') - 0.1, fortFire=T('l18') - 0.08, both=wd('l18', 'solo') - 0.06, end=T('l19') - 0.12)
trans = dict(no='cut', tamp='whip', walk='cut', arrest='cut', release='whip', row='cut', mayo='cut', huerta='whip', wilson='whip', ypi='flash',
             order='cut', fleet='whip', land='cut', cadets='cut', months='whip', mayo2='flash', salute='cut', fortFire='cut', both='whip', end='flash')
a, b = S['salute'] + 0.25, S['fortFire'] - 0.15
salvo = [a + (b - a) * (i / 20) ** 0.9 for i in range(21)]
tMx, tBoth = wd('l18', 'dispararlos') + 0.1, wd('l18', 'mismo') + 0.05
tCad = [wd('l14', 'salen'), wd('l14', 'defender'), wd('l14', 'puerto')]

N = int(DUR * SR); rng = np.random.default_rng(14); t = np.arange(N) / SR
def env(n, a, d, s=0.0):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); e[na:] = np.exp(-np.arange(n - na) / (d * SR)) * (1 - s) + s; return e
def place(buf, sig, at, g=1.0):
    i = int(at * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(len(buf), i + len(sig))
    if i < len(buf): buf[i:j] += sig[:j - i] * g
def lp(x, k):  # pasa-bajos de un polo, por FFT
    n = int(min(len(x), 6 / k)) + 1; h = k * (1 - k) ** np.arange(n)
    m = 1 << int(np.ceil(np.log2(len(x) + n))); return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:len(x)]
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
def tone(f, d, a=0.004, dec=0.2, harm=(1, 0.4, 0.15)):
    n = int(d * SR); tt = np.arange(n) / SR; return sum(h * np.sin(2 * np.pi * f * (k + 1) * tt) for k, h in enumerate(harm)) * env(n, a, dec)
def noise(d, k=0.2): return lp(rng.standard_normal(int(d * SR)), k)

music = np.zeros(N)
def snare(at, g=1.0, d=0.12):
    n = int(d * SR); place(music, (rng.standard_normal(n) * 0.7 + np.sin(2 * np.pi * 190 * np.arange(n) / SR) * 0.4) * env(n, 0.001, d / 4), at, 0.16 * g)
def kick(at, g=1.0):
    n = int(0.3 * SR); tt = np.arange(n) / SR; place(music, np.sin(2 * np.pi * (52 + 90 * np.exp(-tt * 30)) * tt) * env(n, 0.001, 0.12), at, 0.5 * g)
def brass(m, at, d, g=1.0):  # metal de banda militar: armónicos + vibrato
    n = int(d * SR); tt = np.arange(n) / SR; f = mid(m) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * tt))
    ph = 2 * np.pi * np.cumsum(f) / SR; s = sum(h * np.sin((k + 1) * ph) for k, h in enumerate((1, 0.7, 0.5, 0.3, 0.2, 0.1)))
    place(music, s * env(n, 0.03, d * 0.6, 0.5) * np.minimum(1, (n - np.arange(n)) / (0.05 * SR)), at, 0.06 * g)

# 1) marcha tensa en re menor (redoble + bombo + metales) del inicio a Huerta
beat = 60 / 104; x = 0.0; k = 0
melody = [62, 65, 69, 67, 65, 64, 62, 57]
while x < S['huerta'] - 0.05:
    kick(x, 0.9 if k % 2 == 0 else 0.5)
    for r in range(2): snare(x + beat / 2 + r * beat / 4, 0.7 if r else 1)
    if k % 2 == 0 and S['tamp'] < x < S['mayo'] - 0.3: brass(melody[(k // 2) % 8], x, beat * 1.8, 0.9)
    if k % 4 == 0: brass(50, x, beat * 3.8, 0.7)
    x += beat; k += 1
# redoble largo antes del "No."
rr = np.arange(S['mayo'] - 0.9, S['mayo'] - 0.05, 0.045)
for i, y in enumerate(rr): snare(y, 0.4 + i / len(rr))
# 2) diplomacia: pizzicato tenso (Mayo, Huerta, Wilson)
x = S['mayo']; k = 0; piz = [50, 57, 53, 57, 52, 57, 53, 57]
while x < S['ypi'] - 0.05:
    place(music, tone(mid(piz[k % 8]), 0.25, dec=0.06, harm=(1, 0.5, 0.2)), x, 0.2)
    if k % 4 == 0: kick(x, 0.6)
    x += beat / 2; k += 1
for i, y in enumerate([S['mayo'] + 0.02, wd('l09', 'condición'), wd('l10', 'no')]): brass(45 if i < 2 else 44, y, 0.9, 1.4)
# 3) el barco y la invasión: la marcha vuelve más intensa (timbales + metales)
x = S['ypi']; k = 0; mel2 = [62, 62, 65, 69, 70, 69, 65, 64]
while x < S['months'] - 0.05:
    kick(x, 1.0); snare(x + beat / 2, 1.1); snare(x + beat * 0.75, 0.6)
    brass(mel2[k % 8], x, beat * 0.9, 1.1); brass(mel2[k % 8] - 12, x, beat * 0.9, 0.6)
    x += beat; k += 1
# 4) siete meses: reloj acelerado + dron
x = S['months'] + 0.1; step = 0.16
while x < S['mayo2'] - 0.1: place(music, tone(2200, 0.03, dec=0.006, harm=(1,)), x, 0.1); x += step; step = max(0.05, step * 0.88)
n = int((S['mayo2'] - S['months']) * SR); tt = np.arange(n) / SR
place(music, (np.sin(2 * np.pi * 55 * tt) + 0.4 * np.sin(2 * np.pi * 82.4 * tt)) * np.minimum(1, tt / 0.2) * np.minimum(1, (n / SR - tt) / 0.2), S['months'], 0.14)
# 5) la pregunta: nota suspendida
brass(57, S['mayo2'] + 0.05, 1.6, 0.8); brass(62, S['mayo2'] + 0.05, 1.6, 0.6)
# 6) final irónico: dos notas de metal que se esperan ("¿quién primero?") y acorde mayor
for i, (m, y) in enumerate([(62, wd('l19', 'quién')), (66, wd('l19', 'saludaba')), (69, wd('l19', 'primero'))]): brass(m, y, 0.5, 1.2)
n = int((DUR - wd('l19', 'primero') - 0.3) * SR); tt = np.arange(n) / SR
pad = sum(np.sin(2 * np.pi * mid(m) * tt) for m in [62, 66, 69, 74]) / 4 * np.minimum(1, tt / 0.1) * np.exp(-tt / 1.5)
place(music, pad, wd('l19', 'primero') + 0.3, 0.22)
music = music + 0.25 * np.r_[np.zeros(int(0.09 * SR)), music[:-int(0.09 * SR)]]  # sala

# ---------- efectos ----------
sfx = np.zeros(N)
def whoosh(d, k0=0.01, k1=0.15, g=1.0):
    n = int(d * SR); xx = rng.standard_normal(n); seg = 8; y = np.zeros(n)
    for s in range(seg):  # barrido del filtro por tramos
        a2, b2 = s * n // seg, (s + 1) * n // seg; y[a2:b2] = lp(xx[a2:b2], k0 + (k1 - k0) * s / seg)
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2 * 3 * g
def boom(d=1.6, f0=46, g=1.0):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (f0 * np.exp(-tt * 1.4)) * tt) * env(n, 0.002, 0.5) + lp(rng.standard_normal(n), 0.05) * env(n, 0.001, 0.3) * 3 + rng.standard_normal(n) * env(n, 0.0005, 0.02) * 0.6) * g
def crack(g=1.0):  # disparo de fusil
    n = int(0.35 * SR); return (rng.standard_normal(n) * env(n, 0.0003, 0.015) * 1.5 + lp(rng.standard_normal(n), 0.08) * env(n, 0.001, 0.12) * 2) * g
for key, kind in trans.items():
    c = S[key]
    if kind == 'whip': place(sfx, whoosh(0.5, 0.02, 0.25), c - 0.3, 0.45)
    elif kind == 'flash': place(sfx, whoosh(0.4, 0.05, 0.3), c - 0.3, 0.3); place(sfx, tone(1800, 0.6, dec=0.25, harm=(1, 0.5)) * 0.4, c, 0.12)
    else: n = int(0.25 * SR); tt = np.arange(n) / SR; place(sfx, np.sin(2 * np.pi * (60 + 80 * np.exp(-tt * 25)) * tt) * env(n, 0.001, 0.06), c, 0.35)
# moneda: tintineo al aparecer y al caer en "peso"
for y, f in [(wd('l01', 'gastar') - 0.05, 3100), (wd('l01', 'peso'), 4200)]:
    place(sfx, sum(tone(f * r, 0.9, dec=0.35, harm=(1,)) for r in (1, 1.51, 2.02)) / 3, y, 0.25)
# mar y gaviotas en los planos de costa
waves = lp(rng.standard_normal(N), 0.01) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.16 * t) ** 2)
coast = np.zeros(N)
for a2, b2 in [(0, S['huerta']), (S['ypi'], S['order']), (S['fleet'], S['end'] + 0.01), (S['end'], DUR)]: coast[int(a2 * SR):int(b2 * SR)] = 1
coast = lp(coast, 0.0005); sfx += waves * coast * 1.4
for y in [S['tamp'] + 0.4, S['tamp'] + 1.3, S['walk'] + 2.0, S['row'] + 0.6, S['end'] + 0.5]:
    n = int(0.35 * SR); tt = np.arange(n) / SR; f = 1700 + 700 * np.sin(np.pi * tt / 0.35) - 500 * tt
    place(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.02, 0.12) * (1 + 0.5 * np.sin(2 * np.pi * 30 * tt)), y, 0.05)
# pasos en la madera del muelle, bidones que chocan
x = S['walk'] + 0.1
while x < wd('l05', 'arrestan') - 0.1:
    n = int(0.08 * SR); place(sfx, lp(rng.standard_normal(n), 0.15) * env(n, 0.001, 0.02) * 2, x + rng.random() * 0.03, 0.25); x += 0.24
for y in [S['walk'] + 0.6, S['walk'] + 1.7, S['walk'] + 3.1]: place(sfx, tone(620, 0.25, dec=0.06, harm=(1, 0.8, 0.5, 0.3)), y, 0.08)
# arresto: cerrojos de fusil
for i in range(4): n = int(0.06 * SR); place(sfx, rng.standard_normal(n) * env(n, 0.0005, 0.01), wd('l05', 'arrestan') - 0.25 + i * 0.07, 0.35)
# remos
for i in range(int((S['mayo'] - S['row']) / 1.26) + 1):
    n = int(0.4 * SR); place(sfx, lp(rng.standard_normal(n), 0.1) * env(n, 0.05, 0.12), S['row'] + 0.2 + i * 1.26, 0.25)
# bocina del vapor alemán y motor
n = int(1.6 * SR); tt = np.arange(n) / SR
horn = sum(np.sin(2 * np.pi * f * tt) for f in (110, 138.6, 220)) * env(n, 0.12, 1.0, 0.6) * np.minimum(1, (n - np.arange(n)) / (0.2 * SR))
place(sfx, horn, S['ypi'] + 0.5, 0.25)
# escuela naval: tres descargas
for f in tCad:
    for i in range(5): place(sfx, crack(), f + i * 0.07, 0.35)
# los 21 cañonazos: el primero fuerte, los siguientes más cortos y lejanos
for i, y in enumerate(salvo): place(sfx, boom(0.9, 55, 1.0 if i == 0 else 0.55), y, 0.55)
place(sfx, boom(2.0, 42, 1.3), tMx, 0.8)
place(sfx, boom(2.4, 40, 1.4), tBoth, 0.9); place(sfx, boom(2.0, 48, 1.0), tBoth + 0.05, 0.6)
place(sfx, boom(1.8, 44, 0.9), tBoth + 0.9, 0.7)
# bajar la música bajo los cañonazos
duck = np.ones(N)
for y in [tMx, tBoth]: i = int(y * SR); duck[i:i + int(1.2 * SR)] = np.minimum(duck[i:i + int(1.2 * SR)], np.linspace(0.35, 1, int(1.2 * SR)))
mix = music * duck + sfx; mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.5
with wave.open(out, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print('ok', DUR)
