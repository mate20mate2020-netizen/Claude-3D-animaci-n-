"""Música y efectos generados por código (sin samples externos), sincronizados con la narración."""
import json, sys, wave
import numpy as np
SR = 48000
tl = json.load(open(sys.argv[1])); out = sys.argv[2]
L = {l['id']: l for l in tl['lines']}; T = lambda i: L[i]['start']; DUR = tl['duration']
N = int(DUR * SR); rng = np.random.default_rng(5)
t = np.arange(N) / SR
def env_adsr(n, a=0.005, d=0.25, s=0.0):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    e[na:] = np.exp(-np.arange(n - na) / (d * SR)) * (1 - s) + s; return e
def place(buf, sig, at, gain=1.0):
    i = int(at * SR); j = min(len(buf), i + len(sig));
    if i < len(buf): buf[i:j] += sig[:j - i] * gain
def lowpass(x, k):  # filtro de un polo
    y = np.zeros_like(x); a = k; acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def note(f, dur, kind='pluck'):
    n = int(dur * SR); tt = np.arange(n) / SR
    if kind == 'pluck':
        s = np.sin(2*np.pi*f*tt) + 0.35*np.sin(2*np.pi*2*f*tt) + 0.15*np.sin(2*np.pi*3*f*tt)
        return s * env_adsr(n, 0.004, 0.22)
    if kind == 'pad':
        s = sum(np.sin(2*np.pi*f*(1+dv)*tt + p) for dv, p in [(0, 0), (0.003, 1), (-0.004, 2)]) / 3
        e = np.minimum(1, tt / 0.8) * np.minimum(1, (dur - tt) / 0.8); return s * e
    if kind == 'bass':
        return np.sin(2*np.pi*f*tt) * env_adsr(n, 0.01, 0.5, 0.2)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
music = np.zeros(N)
# parte 1: pizzicato juguetón (Am F C G) hasta "Mirá"
beat = 60 / 104; prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]
pat = [0, 2, 1, 2, 0, 2, 1, 2]
tt0, k = 0.2, 0
end1 = T('mira') - 0.1
while tt0 < end1:
    root, ch = prog[(k // 8) % 4]
    m = ch[pat[k % 8] % 3] + 12
    place(music, note(mid(m), 0.5), tt0, 0.22)
    if k % 4 == 0: place(music, note(mid(root - 12), beat * 4, 'bass'), tt0, 0.35)
    tt0 += beat / 2; k += 1
# parte 2: pads cálidos y melancólicos
for i, (a, chord) in enumerate([(T('mira'), [45, 52, 57, 60]), (T('hosp1') + 3, [41, 48, 53, 57]), (T('hosp2'), [43, 50, 55, 59]), (T('rev1'), [40, 47, 52, 56])]):
    nxt = [T('hosp1') + 3, T('hosp2'), T('rev1'), T('rev2')][i]
    for m in chord: place(music, note(mid(m), nxt - a + 0.8, 'pad'), a, 0.1)
# final: nota grave sostenida tras "nunca volvieron"
for m in [33, 45, 52]: place(music, note(mid(m), DUR - T('rev2') + 0.2, 'pad'), T('rev2') + 0.2, 0.13)
music = np.convolve(music, np.r_[1, np.zeros(int(0.09 * SR)), 0.25, np.zeros(int(0.13 * SR)), 0.12], mode='full')[:N]  # pequeño eco
sfx = np.zeros(N)
def whoosh(dur=1.1, up=True):
    n = int(dur * SR); x = rng.standard_normal(n); cut = np.linspace(0.01, 0.12, n) if up else np.linspace(0.12, 0.01, n)
    y = np.zeros(n); acc = 0.0
    for i in range(n): acc += cut[i] * (x[i] - acc); y[i] = acc
    e = np.sin(np.linspace(0, np.pi, n)) ** 2; return y * e * 3
for at in [T('setup1') + 0.1, T('setup2') - 0.6, T('tail') - 0.3, T('fus') - 0.2, T('hosp1') + 0.2, T('rev1') - 0.4]:
    place(sfx, whoosh(1.2), at, 0.35)
place(sfx, whoosh(2.2), T('rev2') - 0.2, 0.45)
# avión lejano que regresa (zumbido de motores radiales)
a0, a1 = T('setup1') - 1.5, T('setup2') + 0.5; n = int((a1 - a0) * SR); tt = np.arange(n) / SR
eng = (np.sin(2*np.pi*58*tt) + 0.6*np.sin(2*np.pi*116*tt + np.sin(2*np.pi*7*tt)) + 0.3*rng.standard_normal(n))
eng = lowpass(eng, 0.05) * np.sin(np.linspace(0, np.pi, n)) ** 1.5; place(sfx, eng, a0, 0.5)
# "ping" cuando se encienden los agujeros
def ping(f=1320):
    n = int(0.5 * SR); tt = np.arange(n) / SR; return (np.sin(2*np.pi*f*tt) + 0.3*np.sin(2*np.pi*f*2.01*tt)) * env_adsr(n, 0.002, 0.12)
for at in [T('mock1') + 0.45, T('tail') + 0.1, T('fus') + 0.1, T('rev1') + 0.1]: place(sfx, ping(), at, 0.12)
# golpe grave en la revelación
n = int(1.6 * SR); tt = np.arange(n) / SR
boom = np.sin(2*np.pi*(55 * np.exp(-tt * 2))*tt) * env_adsr(n, 0.003, 0.5) + lowpass(rng.standard_normal(n), 0.03) * env_adsr(n, 0.002, 0.15) * 2
nunca = [w for w in L['rev2']['words'] if w['w'].startswith('nunca')][0]['s']
place(sfx, boom, nunca - 0.02, 0.6)
# ambiente: viento suave
wind = lowpass(rng.standard_normal(N), 0.004) * (1 + 0.5*np.sin(2*np.pi*0.13*t)); sfx += wind * 0.35
# la música baja bajo la voz y se corta un instante antes de "nunca"
duck = np.ones(N); i = int((nunca - 0.6) * SR); j = int((nunca + 0.1) * SR); duck[i:j] = np.linspace(1, 0.15, j - i); duck[j:] = 0.15
duck[int((nunca + 1.0) * SR):] = 1.0
mix = music * duck * 0.8 + sfx
mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.5
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(out, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
