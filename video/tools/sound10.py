"""Música y efectos del clip de 10 s (generados por código), sincronizados con audio10/timeline.json."""
import json, sys, wave, re
import numpy as np
SR = 48000
tl = json.load(open(sys.argv[1])); out = sys.argv[2]
L = {l['id']: l for l in tl['lines']}; DUR = tl['duration']
def wd(i, w): return next(x['s'] for x in L[i]['words'] if re.sub(r'[¡¿.,!?]', '', x['w']).lower().startswith(w))
N = int(DUR * SR); rng = np.random.default_rng(3); t = np.arange(N) / SR
def env(n, a, d, s=0.0):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); e[na:] = np.exp(-np.arange(n - na) / (d * SR)) * (1 - s) + s; return e
def place(buf, sig, at, g=1.0):
    i = int(at * SR); j = min(len(buf), i + len(sig))
    if 0 <= i < len(buf): buf[i:j] += sig[:j - i] * g
def lp(x, k):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc += k * (x[i] - acc); y[i] = acc
    return y
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(f, d=0.4):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2*np.pi*f*tt) + 0.35*np.sin(4*np.pi*f*tt) + 0.12*np.sin(6*np.pi*f*tt)) * env(n, 0.003, 0.16)
def bass(f, d):
    n = int(d * SR); tt = np.arange(n) / SR; return np.sin(2*np.pi*f*tt) * env(n, 0.01, 0.35, 0.15)
nunca = wd('n2', 'nunca')
# pizzicato con tensión (Dm - Bb - Gm - A), se corta en seco antes de "nunca"
music = np.zeros(N); beat = 60 / 118; prog = [(50, [62, 65, 69]), (46, [62, 65, 70]), (43, [62, 67, 70]), (45, [61, 64, 69])]
k, x = 0, 0.05
while x < nunca - 0.15:
    root, ch = prog[(k // 8) % 4]
    place(music, pluck(mid(ch[[0, 2, 1, 2][k % 4]] + (12 if k % 8 >= 4 else 0))), x, 0.2)
    if k % 4 == 0: place(music, bass(mid(root - 12), beat * 2), x, 0.4)
    x += beat / 2; k += 1
# pad grave en el remate
n = int((DUR - nunca) * SR); tt = np.arange(n) / SR
pad = sum(np.sin(2*np.pi*mid(m)*tt) for m in [38, 45, 50, 53]) / 4 * np.minimum(1, tt / 0.3) * np.minimum(1, (DUR - nunca - tt) / 0.4)
place(music, pad, nunca, 0.35)
music = np.convolve(music, np.r_[1, np.zeros(int(0.09 * SR)), 0.25], mode='full')[:N]
sfx = np.zeros(N)
def whoosh(d=0.5):
    n = int(d * SR); y = lp(rng.standard_normal(n), 0.09); return y * np.sin(np.linspace(0, np.pi, n)) ** 2 * 3
cuts = [wd('n1', 'los'), L['o1']['start'], wd('o1', 'donde'), L['w1']['start'], L['n2']['start']]
for c in cuts: place(sfx, whoosh(), c - 0.3, 0.32)
# motor radial del avión que vuelve, con petardeo del motor dañado
n = int(1.9 * SR); tt = np.arange(n) / SR
eng = np.sin(2*np.pi*62*tt) + 0.6*np.sin(2*np.pi*124*tt + np.sin(2*np.pi*9*tt)) + 0.4*rng.standard_normal(n)
eng = lp(eng, 0.06) * np.minimum(1, tt / 0.2) * np.minimum(1, (1.9 - tt) / 0.3); place(sfx, eng, 0, 0.6)
for b in [0.35, 0.8, 1.2]: place(sfx, lp(rng.standard_normal(int(0.12 * SR)), 0.2) * env(int(0.12 * SR), 0.002, 0.03) * 3, b, 0.4)
def ping(f=1320):
    n = int(0.45 * SR); tt = np.arange(n) / SR; return (np.sin(2*np.pi*f*tt) + 0.3*np.sin(2*np.pi*f*2.01*tt)) * env(n, 0.002, 0.1)
for i, at in enumerate([wd('n1', 'acribillados'), wd('o1', 'donde') + 0.05]):
    place(sfx, ping(1320 + 180 * i), at, 0.13); place(sfx, ping(1760 + 180 * i), at + 0.08, 0.08)
# "No." de Wald: golpecito cómico
n = int(0.25 * SR); tt = np.arange(n) / SR; place(sfx, np.sin(2*np.pi*(220*np.exp(-tt*6))*tt) * env(n, 0.002, 0.07), L['w1']['start'], 0.35)
# golpe grave en "nunca"
n = int(1.8 * SR); tt = np.arange(n) / SR
boom = np.sin(2*np.pi*(55*np.exp(-tt*2))*tt) * env(n, 0.003, 0.55) + lp(rng.standard_normal(n), 0.03) * env(n, 0.002, 0.15) * 2
place(sfx, boom, nunca - 0.02, 0.7)
sfx += lp(rng.standard_normal(N), 0.004) * (1 + 0.5*np.sin(2*np.pi*0.2*t)) * 0.35  # viento
mix = music * 0.8 + sfx; mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.5
with wave.open(out, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print('ok', DUR)
