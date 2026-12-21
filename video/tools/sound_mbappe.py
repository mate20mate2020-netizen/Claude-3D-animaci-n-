"""Música y efectos del short "¿Y si Mbappé fuera el rey de Francia?" (todo sintetizado), alineados con audio_mbap/timeline.json.
Uso: python3 tools/sound_mbappe.py audio_mbap/timeline.json audio_mbap/bed.wav"""
import json, sys, wave, re
import numpy as np
SR = 48000
tl = json.load(open(sys.argv[1])); out = sys.argv[2]
L = {l['id']: l for l in tl['lines']}; DUR = tl['duration']
def wd(i, w, nth=0):
    m = [x['s'] for x in L[i]['words'] if re.sub(r'[¡¿.,!?:…]', '', x['w']).lower().startswith(w)]
    return m[nth] if len(m) > nth else (m[0] if m else L[i]['start'])
st = lambda i: L[i]['start']
T = dict(y1789=wd('l01', '1789'), rev=wd('l01', 'revolución'), pero=wd('l01', 'pero'), luis=wd('l01', 'luis'), esta2=wd('l01', 'está', 1), decreto=wd('l02', 'decreto'),
         correr=wd('l02', 'correr'), cien=wd('l02', '100'), once=wd('l02', '11'), imp=wd('l03', 'impuestos'), dobles=wd('l03', 'dobles'), por=wd('l04', 'por'), tiros=wd('l04', 'tiros'),
         rey1=wd('l04', 'rey'), nunca=wd('l05', 'nunca'), iso=wd('l06', 'isotónicas'), por2=wd('l07', 'por'), estadio=wd('l07', 'estadio'), guerra=wd('l08', 'guerra'),
         partido=wd('l09', 'partido'), once2=wd('l09', '11'), siete=wd('l10', '7'), mb=wd('l10', 'mbappé'), y1792=wd('l12', '1792'), obligaron=wd('l12', 'obligaron'),
         alcanzar=wd('l13', 'alcanzar'), sigue=wd('l14', 'sigue'), rey=wd('l15', 'rey'))
S = dict(trono=T['pero'] - 0.06, king=T['esta2'] - 0.06, decree=st('l02') - 0.08, run=T['correr'] - 0.06, tax=st('l03') - 0.08, guill=st('l04') - 0.08, pen=T['tiros'] - 0.06,
         save=st('l05') - 0.06, banq=st('l06') - 0.08, spit=T['iso'] - 0.2, bast=st('l07') - 0.08, stad=T['estadio'] - 0.06, eng=st('l08') - 0.08, reply=st('l09') - 0.08,
         match=st('l10') - 0.06, seven=T['mb'] - 0.06, tired=st('l11') - 0.08, storm=st('l12') - 0.08, flee=T['obligaron'] - 0.06, chase=st('l13') - 0.06,
         sunset=st('l14') - 0.08, crown=st('l15') - 0.08, rey=T['rey'] - 0.05)
trans = dict(trono='whip', king='punch', decree='whip', run='cut', tax='whip', guill='whip', pen='cut', save='punch', banq='whip', spit='cut', bast='flash', stad='flash',
             eng='whip', reply='cut', match='punch', seven='cut', tired='whip', storm='flash', flee='whip', chase='cut', sunset='flash', crown='cut', rey='punch')

N = int(DUR * SR); rng = np.random.default_rng(1789); t = np.arange(N) / SR
def env(n, a, d, s=0.0):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); e[na:] = np.exp(-np.arange(n - na) / (d * SR)) * (1 - s) + s; return e
def place(buf, sig, at, g=1.0):
    i = int(at * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(len(buf), i + len(sig))
    if i < len(buf) and j > i: buf[i:j] += sig[:j - i] * g
def lp(x, k):
    n = int(min(len(x), 6 / k)) + 1; h = k * (1 - k) ** np.arange(n)
    m = 1 << int(np.ceil(np.log2(len(x) + n))); return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:len(x)]
hp = lambda x, k: x - lp(x, k)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
ramp = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
def noise(d): return rng.standard_normal(int(d * SR))
def whoosh(d, k0=0.01, k1=0.18):
    n = int(d * SR); xx = rng.standard_normal(n); seg = 8; y = np.zeros(n)
    for s in range(seg): a2, b2 = s * n // seg, (s + 1) * n // seg; y[a2:b2] = lp(xx[a2:b2], k0 + (k1 - k0) * s / seg)
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2 * 3
def boom(d=1.2, f0=55):
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (f0 * np.exp(-tt * 1.6)) * tt) * env(n, 0.002, 0.35) + lp(rng.standard_normal(n), 0.05) * env(n, 0.001, 0.2) * 2
def bell(f, d=1.5):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 4) + 0.25 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 8)) * env(n, 0.002, d * 0.35)
def thump(d=0.12, f=90):
    n = int(d * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * f * (1 - tt * 3) * tt) * env(n, 0.001, d * 0.3) + lp(rng.standard_normal(n), 0.15) * env(n, 0.001, 0.01)
def step(): n = int(0.05 * SR); return lp(rng.standard_normal(n), 0.25) * env(n, 0.001, 0.012) * 1.5

# ---------- música ----------
music = np.zeros(N)
def harp(m, at, g=1.0, d=0.6):  # clavecín: muchos armónicos, ataque seco, caída rápida
    f = mid(m); n = int(d * SR); tt = np.arange(n) / SR
    s = sum((0.9 ** k) * np.sin(2 * np.pi * f * k * tt + k) * np.exp(-tt * (3 + k * 1.2)) for k in range(1, 12))
    s += 0.3 * hp(rng.standard_normal(n), 0.3) * np.exp(-tt * 120)
    place(music, s * env(n, 0.001, d), at, 0.05 * g)
def pad(ms, at, d, g=1.0):
    n = int(d * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        for det in (-0.08, 0, 0.08): f = mid(m + det); s += np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)
    e = np.minimum(1, tt / 0.3) * np.minimum(1, np.maximum(0, d - tt) / 0.3); place(music, lp(s, 0.12) * e, at, 0.012 * g)
def minuet(t0, t1, bpm, chords, mel, g=1.0, beats=3):
    b = 60 / bpm; x, k = t0, 0
    while x < t1 - 0.05:
        ch = chords[(k // (beats * 2)) % len(chords)]; pos = k % beats
        harp(ch[0] - 12 if pos == 0 else ch[1 + (pos % 2)], x, 1.0 * g, 0.5)
        harp(mel[k % len(mel)], x, 0.9 * g, 0.45)
        if k % 2 == 1: harp(mel[(k + 3) % len(mel)] + 12, x + b / 2, 0.5 * g, 0.3)
        x += b; k += 1
D_ = [[50, 57, 62, 66], [55, 59, 62, 67], [57, 61, 64, 69], [50, 57, 62, 66]]
Dm = [[50, 57, 62, 65], [46, 53, 58, 62], [45, 52, 57, 61], [50, 57, 62, 65]]
melM = [74, 76, 78, 79, 78, 76, 74, 73, 74, 81, 79, 78, 76, 74, 76, 73]
melm = [74, 72, 70, 69, 70, 72, 69, 65, 67, 69, 70, 67, 69, 65, 64, 62]
minuet(0.1, S['match'], 132, D_, melM, 1.0)
pad([50, 57, 62, 66], 0, S['match'], 0.9)
# estadio: bombo en negras, bajo y cánticos
bpm = 128; b = 60 / bpm; x = S['match']; k = 0
while x < S['tired']:
    place(music, thump(0.25, 70), x, 0.5); place(music, hp(noise(0.06), 0.4) * env(int(0.06 * SR), 0.001, 0.02), x + b / 2, 0.12)
    n = int(b * SR); tt = np.arange(n) / SR; place(music, np.sin(2 * np.pi * mid([38, 38, 45, 43][(k // 4) % 4]) * tt) * env(n, 0.005, b * 0.6), x, 0.18)
    x += b; k += 1
# cansancio: clavecín lento en menor
minuet(S['tired'], S['storm'], 80, Dm, melm, 0.7)
pad([50, 57, 62, 65], S['tired'], S['storm'] - S['tired'], 1.0)
# toma del palacio y huida: ostinato rápido en menor + timbales
x = S['storm']; b = 60 / 168; k = 0
while x < S['sunset']:
    harp([62, 65, 69, 65, 62, 65, 70, 65][k % 8] + (12 if x > S['flee'] else 0), x, 0.9, 0.25)
    if k % 2 == 0: place(music, thump(0.3, 55), x, 0.35)
    x += b; k += 1
pad([50, 57, 62, 65], S['storm'], S['sunset'] - S['storm'], 1.3)
# atardecer y corona: lento, mayor, acorde final
minuet(S['sunset'], S['rey'] - 0.1, 72, D_, melM, 0.6)
pad([50, 57, 62, 66, 69], S['sunset'], DUR - S['sunset'], 1.4)
for m in [50, 57, 62, 66, 69, 74]: harp(m, S['rey'] + 0.02, 1.6, 2.5)

# ---------- efectos ----------
sfx = np.zeros(N)
for name, kind in trans.items():
    a = S[name]
    if kind == 'whip': place(sfx, whoosh(0.4), a - 0.2, 0.22)
    elif kind == 'punch': place(sfx, boom(0.5, 80), a, 0.3); place(sfx, hp(noise(0.08), 0.2) * env(int(0.08 * SR), 0.001, 0.02), a, 0.25)
    elif kind == 'flash': place(sfx, hp(noise(0.5), 0.05) * env(int(0.5 * SR), 0.001, 0.12), a, 0.2); place(sfx, bell(mid(88), 1.0), a, 0.05)
    else: place(sfx, lp(noise(0.05), 0.3) * env(int(0.05 * SR), 0.001, 0.015), a, 0.12)
def crowd(t0, t1, g, k=0.02):  # murmullo/rugido de multitud
    n = int((t1 - t0) * SR); x2 = lp(rng.standard_normal(n), k) * 6; tt = np.arange(n) / SR
    x2 *= (1 + 0.3 * np.sin(2 * np.pi * 0.7 * tt)) * np.minimum(1, tt / 0.3) * np.minimum(1, (tt[-1] - tt) / 0.3 + 1e-3); place(sfx, x2, t0, g)
crowd(0, S['trono'], 0.05); crowd(T['rev'] - 0.1, S['trono'], 0.08, 0.05)
place(sfx, boom(1.2, 50), T['y1789'], 0.35)
# trono: tacho rojo sobre Luis XVI
place(sfx, hp(noise(0.25), 0.2) * env(int(0.25 * SR), 0.01, 0.08), T['luis'] + 0.05, 0.15)
# jueguitos con la pelota
x = S['king']
while x < S['decree']: place(sfx, thump(0.08, 140), x, 0.25); x += np.pi / 5.2
# fanfarria y sello del decreto
for j, m in enumerate([67, 72, 76, 79]):
    n = int(0.22 * SR); tt = np.arange(n) / SR; f = mid(m); s = sum(h * np.sin(2 * np.pi * f * (k + 1) * tt) for k, h in enumerate((1, 0.7, 0.5, 0.35, 0.2))) * env(n, 0.02, 0.15, 0.3)
    place(sfx, lp(s, 0.3), S['decree'] + 0.05 + j * 0.12, 0.07)
place(sfx, hp(noise(0.5), 0.1) * env(int(0.5 * SR), 0.05, 0.2), S['decree'], 0.08)
place(sfx, thump(0.2, 60), T['decreto'] + 0.35, 0.5)
# corridas: pasos rápidos y jadeos
for y in np.arange(S['run'], S['tax'], 0.09): place(sfx, step(), y + rng.random() * 0.03, 0.1)
for y in np.arange(S['tax'], S['guill'], 0.17): place(sfx, step(), y, 0.13)
for j in range(10): place(sfx, bell(2600 + rng.random() * 2200, 0.25), T['dobles'] - 0.1 + j * 0.05, 0.04)
# guillotina que se hunde y arco que aparece (resorte)
crowd(S['guill'], S['banq'], 0.05)
place(sfx, boom(0.6, 70), T['por'], 0.3)
n = int(0.5 * SR); tt = np.arange(n) / SR; place(sfx, np.sin(2 * np.pi * (300 + 200 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt * 5)) * tt) * env(n, 0.005, 0.25), T['por'] + 0.2, 0.12)
# penal: patada, silbido de la pelota, atajada; abucheo
kick = T['rey1'] - 0.35; place(sfx, thump(0.1, 120), kick, 0.4); place(sfx, whoosh(0.42, 0.05, 0.3), kick, 0.15); place(sfx, thump(0.15, 80), kick + 0.42, 0.5)
crowd(kick + 0.45, S['banq'], 0.09, 0.012)
# banquete: copas que tintinean; escupida azul
for j in range(4): place(sfx, bell(3200 + j * 300, 0.6), S['banq'] + 0.2 + j * 0.25, 0.05)
for d0 in (0, 0.07, 0.15): place(sfx, hp(noise(0.3), 0.15) * env(int(0.3 * SR), 0.005, 0.08), T['iso'] + d0, 0.18)
# Bastilla que se hunde: retumbo largo
d = T['estadio'] - T['por2'] + 0.4; n = int(d * SR); place(sfx, lp(rng.standard_normal(n), 0.006) * 9 * np.minimum(1, np.arange(n) / (0.2 * SR)), T['por2'], 0.4)
# estadio: rugido; guerra: tambor y cañón
crowd(S['stad'], S['eng'] + 0.2, 0.12, 0.05)
for j in range(6): place(sfx, thump(0.2, 80), S['eng'] + 0.1 + j * 0.2, 0.25)
place(sfx, boom(1.5, 45), T['guerra'], 0.5)
# silbato del árbitro
n = int(0.6 * SR); tt = np.arange(n) / SR; place(sfx, np.sin(2 * np.pi * (2900 + 120 * np.sign(np.sin(2 * np.pi * 30 * tt))) * tt) * env(n, 0.01, 0.4, 0.5) * np.minimum(1, (n - np.arange(n)) / (0.05 * SR)), T['partido'], 0.08)
# partido: rugido grande, red y corneta en el 7-0
crowd(S['match'], S['tired'], 0.16, 0.06)
for j in range(7): place(sfx, hp(noise(0.12), 0.2) * env(int(0.12 * SR), 0.002, 0.04), T['siete'] - 0.3 + j * 0.09, 0.1)
n = int(1.0 * SR); tt = np.arange(n) / SR; horn = sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (233, 294, 349)) * env(n, 0.02, 0.8, 0.6) * np.minimum(1, (n - np.arange(n)) / (0.1 * SR))
place(sfx, lp(horn, 0.2), T['siete'], 0.09)
for j in range(8): place(sfx, thump(0.06, 400 + j * 50), S['seven'] + 0.1 + j * 0.12, 0.08)
# cansancio: jadeos
for y in np.arange(S['tired'] + 0.1, S['storm'], 0.45):
    n = int(0.3 * SR); place(sfx, lp(hp(rng.standard_normal(n), 0.05), 0.35) * np.sin(np.linspace(0, np.pi, n)), y, 0.08)
# toma del palacio: multitud furiosa, antorchas; 1792 golpe
crowd(S['storm'], S['chase'], 0.14, 0.04); place(sfx, boom(1.2, 50), T['y1792'], 0.4)
tor = (t > S['storm']) & (t < S['chase']); sfx += hp(rng.standard_normal(N), 0.5) * 0.01 * tor * (rng.random(N) < 0.02)
for y in np.arange(S['flee'], S['sunset'], 0.075): place(sfx, step(), y, 0.12)
place(sfx, whoosh(0.5, 0.02, 0.4), S['chase'] + 0.4, 0.3)
# atardecer: viento; corona: destellos; REY: golpe final
wind = lp(rng.standard_normal(N), 0.003) * 4 * ((t > S['sunset']) & (t < S['crown'] + 1.0)); sfx += wind * 0.06
for j, m in enumerate([86, 90, 93, 98, 102]): place(sfx, bell(mid(m), 0.9), S['crown'] + 0.3 + j * 0.08, 0.05)
place(sfx, boom(1.6, 48), T['rey'], 0.5); place(sfx, bell(mid(86), 1.6) + bell(mid(90), 1.6), T['rey'] + 0.02, 0.08)
fade = 1 - ramp(t, DUR - 0.6, DUR)
mix = (music + sfx) * fade; mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.5
with wave.open(out, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print('ok', DUR)
