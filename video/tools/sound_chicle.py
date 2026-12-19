"""Música y efectos de "El chicle de Santa Anna" (todo sintetizado), alineados con audio_chic/timeline.json.
Uso: python3 tools/sound_chicle.py audio_chic/timeline.json audio_chic/bed.wav"""
import json, sys, wave, re
import numpy as np
SR = 48000
tl = json.load(open(sys.argv[1])); out = sys.argv[2]
L = {l['id']: l for l in tl['lines']}; DUR = tl['duration']
def wd(i, w, nth=0): return [x['s'] for x in L[i]['words'] if re.sub(r'[¡¿.,!?:]', '', x['w']).lower().startswith(w)][nth]
st = lambda i: L[i]['start']
T = dict(perd=wd('l01', 'perdió'), ny=wd('l01', 'se'), resina=wd('l02', 'resina'), once=wd('l03', 'once'), sin=wd('l04', 'sin'), eu=wd('l05', 'estados'), sust=wd('l05', 'sustituto'),
         caucho=wd('l05', 'caucho'), gan=wd('l06', 'ganancias'), ejer=wd('l06', 'ejército'), regr=wd('l06', 'regresar'), thomas=wd('l07', 'thomas'), hierve=wd('l08', 'hierve'), mezcla=wd('l08', 'mezcla'),
         llantas=wd('l08', 'llantas'), botas=wd('l08', 'botas'), jug=wd('l08', 'juguetes'), nada=wd('l09', 'nada'), cent1=wd('l10', 'centavo'), cent2=wd('l12', 'centavo'), entiende=wd('l13', 'entiende'),
         rico=wd('l15', 'rico'), chicle=wd('l16', 'chicle'), chiclets=wd('l17', 'chiclets'), adams=wd('l17', 'adams'))
S = dict(ny=T['ny'] - 0.06, jungle=T['resina'] - 0.06, intro=st('l03') - 0.1, eleven=T['once'] - 0.05, broke=st('l04') - 0.08, idea=st('l05') - 0.1, board=T['sust'] - 0.05,
         army=st('l06') - 0.1, hand=st('l07') - 0.1, adams=T['thomas'] - 0.05, boil=st('l08') - 0.08, tire=T['llantas'] - 0.05, boot=T['botas'] - 0.05, toy=T['jug'] - 0.05,
         fail=st('l09') - 0.08, leave=st('l10') - 0.1, ware=st('l11') - 0.1, pharm=st('l12') - 0.1, girl=wd('l12', 'niña') - 0.05, eureka=st('l13') - 0.08,
         saEnd=st('l14') - 0.1, rich=st('l15') - 0.08, chicle=st('l16') - 0.1, tienda=st('l17') - 0.1, box=T['chiclets'] - 0.05, adamsBox=T['adams'] - 0.05)
trans = dict(ny='whip', jungle='cut', intro='flash', eleven='punch', broke='cut', idea='whip', board='cut', army='whip', hand='whip', adams='punch', boil='cut', tire='cut', boot='cut', toy='cut',
             fail='punch', leave='whip', ware='cut', pharm='whip', girl='cut', eureka='punch', saEnd='flash', rich='whip', chicle='cut', tienda='flash', box='cut', adamsBox='punch')

N = int(DUR * SR); rng = np.random.default_rng(1866); t = np.arange(N) / SR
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
def tone(f, d, a=0.004, dec=0.2, harm=(1, 0.4, 0.15)):
    n = int(d * SR); tt = np.arange(n) / SR; return sum(h * np.sin(2 * np.pi * f * (k + 1) * tt) for k, h in enumerate(harm)) * env(n, a, dec)
def whoosh(d, k0=0.01, k1=0.18):
    n = int(d * SR); xx = rng.standard_normal(n); seg = 8; y = np.zeros(n)
    for s in range(seg): a2, b2 = s * n // seg, (s + 1) * n // seg; y[a2:b2] = lp(xx[a2:b2], k0 + (k1 - k0) * s / seg)
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2 * 3
def boom(d=1.2, f0=55):
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (f0 * np.exp(-tt * 1.6)) * tt) * env(n, 0.002, 0.35) + lp(rng.standard_normal(n), 0.05) * env(n, 0.001, 0.2) * 2
def bell(f, d=1.5, g=1.0):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 4) + 0.25 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 8)) * env(n, 0.002, d * 0.35) * g

# ---------- música: vals de pizzicato en re menor (época), pasa a mayor con la idea de Adams ----------
music = np.zeros(N)
def pluck(m, at, g=1.0, d=0.35):  # cuerda pulsada (Karplus-Strong simple)
    f = mid(m); n = int(d * SR); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); y = np.zeros(n)
    for i in range(n): y[i] = buf[i % p]; buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    place(music, y * env(n, 0.001, d * 0.5), at, 0.22 * g)
def pad(ms, at, d, g=1.0):
    n = int(d * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        for det in (-0.1, 0, 0.1): f = mid(m + det); s += np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)
    e = np.minimum(1, tt / 0.4) * np.minimum(1, np.maximum(0, d - tt) / 0.4); place(music, lp(s, 0.12) * e, at, 0.014 * g)
beat = 60 / 132
minor = [[50, 57, 62, 65], [55, 58, 62, 67], [45, 57, 61, 64], [50, 57, 62, 65]]   # Dm Gm A Dm
major = [[50, 57, 62, 66], [55, 59, 62, 67], [45, 57, 61, 64], [50, 57, 62, 66]]   # D G A D
mel_m = [74, 72, 70, 69, 70, 72, 69, 65, 67, 69, 70, 67, 69, 65, 64, 62]
mel_M = [74, 76, 78, 79, 81, 78, 74, 76, 79, 78, 76, 74, 73, 76, 74, 74]
x, k = 0.15, 0
quiet = [(S['broke'], S['idea']), (S['fail'], S['ware'] + 0.5), (S['saEnd'], S['rich'])]
while x < DUR - 0.8:
    happy = x > S['eureka'] and not (S['saEnd'] <= x < S['rich'])
    ch = (major if happy else minor)[(k // 6) % 4]; bar = k % 3
    q = any(a <= x < b for a, b in quiet)
    g = 0.45 if q else 1.0
    pluck(ch[0] - 12, x, 1.1 * g) if bar == 0 else [pluck(n, x, 0.6 * g) for n in ch[1:3]]
    if not q and k % 2 == 0: pluck((mel_M if happy else mel_m)[(k // 2) % 16], x, 0.9 * g)
    x += beat; k += 1
pad([50, 57, 62, 65], 0, S['broke'] + 0.3, 1.0); pad([48, 55, 60, 63], S['broke'], S['idea'] - S['broke'] + 0.2, 1.2)
pad([50, 57, 62, 65], S['idea'], S['fail'] - S['idea'], 0.8); pad([46, 53, 58, 62], S['fail'], S['pharm'] - S['fail'], 1.2)
pad([45, 52, 57, 61], S['pharm'], S['eureka'] - S['pharm'], 1.0); pad([50, 57, 62, 66, 69], S['eureka'], S['saEnd'] - S['eureka'], 1.4)
pad([46, 53, 58, 61], S['saEnd'], S['rich'] - S['saEnd'], 1.3); pad([50, 57, 62, 66, 69], S['rich'], DUR - S['rich'], 1.3)

# ---------- efectos ----------
sfx = np.zeros(N)
for name, kind in trans.items():
    a = S[name]
    if kind == 'whip': place(sfx, whoosh(0.4), a - 0.2, 0.22)
    elif kind == 'punch': place(sfx, boom(0.5, 80), a, 0.3); place(sfx, hp(noise(0.08), 0.2) * env(int(0.08 * SR), 0.001, 0.02), a, 0.25)
    elif kind == 'flash': place(sfx, hp(noise(0.5), 0.05) * env(int(0.5 * SR), 0.001, 0.12), a, 0.2); place(sfx, bell(mid(88), 1.0), a, 0.05)
    else: place(sfx, lp(noise(0.05), 0.3) * env(int(0.05 * SR), 0.001, 0.015), a, 0.12)
# mapa: sello que estampa "1848" y la mitad que se pierde
place(sfx, boom(1.4, 45), T['perd'], 0.6); place(sfx, hp(noise(0.25), 0.1) * env(int(0.25 * SR), 0.001, 0.05), T['perd'], 0.3)
# Nueva York: pasos con pata de palo (tac de madera) y carruaje lejano
tN = np.arange(S['ny'] + 0.1, S['ny'] + 2.2, 0.36)
for i, y in enumerate(tN):
    n = int(0.06 * SR); s = (np.sin(2 * np.pi * (900 if i % 2 else 380) * np.arange(n) / SR) + hp(noise(0.06), 0.3) * 0.5) * env(n, 0.001, 0.012); place(sfx, s, y, 0.16)
for y in np.arange(S['ny'], S['jungle'], 0.5): place(sfx, lp(noise(0.08), 0.1) * env(int(0.08 * SR), 0.002, 0.03), y, 0.05)
# selva: pájaros e insectos
for i in range(6):
    y = S['jungle'] + 0.1 + i * 0.25; n = int(0.12 * SR); tt = np.arange(n) / SR; f = 2600 + rng.random() * 1500
    place(sfx, np.sin(2 * np.pi * (f + 800 * np.sin(tt * 60)) * tt) * env(n, 0.005, 0.05), y, 0.05)
jg = (t > S['jungle']) & (t < S['intro']); sfx += hp(rng.standard_normal(N), 0.6) * 0.012 * jg * (np.sin(2 * np.pi * 7 * t) > 0)
# "once veces": golpe dorado
place(sfx, bell(mid(84), 1.2), S['eleven'] + 0.05, 0.12); place(sfx, bell(mid(91), 1.2), S['eleven'] + 0.12, 0.08)
# polilla y bolsillos vacíos
for y in np.arange(T['sin'], S['idea'] - 0.1, 0.04): place(sfx, hp(noise(0.015), 0.4) * env(int(0.015 * SR), 0.001, 0.004), y, 0.04)
# tiza en el pizarrón
for y0 in (S['idea'] + 0.05, T['eu'] - 0.1, T['caucho'] - 0.2):
    for j in range(5): place(sfx, hp(noise(0.08), 0.35) * env(int(0.08 * SR), 0.005, 0.03), y0 + j * 0.09, 0.08)
# ganancias: monedas tintineando; ejército: redoble y pasos
for i in range(14): place(sfx, bell(2400 + rng.random() * 1800, 0.3), T['gan'] - 0.1 + i * 0.07 + rng.random() * 0.03, 0.05)
for i, y in enumerate(np.arange(T['ejer'] - 0.05, S['hand'] - 0.1, 0.11)):
    n = int(0.1 * SR); place(sfx, (rng.standard_normal(n) * 0.7 + np.sin(2 * np.pi * 190 * np.arange(n) / SR) * 0.3) * env(n, 0.001, 0.025), y, 0.08 + 0.04 * (i % 4 == 0))
# entrega de la resina: golpe sordo
place(sfx, boom(0.4, 110), S['hand'] + 1.4, 0.2)
# olla hirviendo (burbujas) y revolver
for y in np.arange(S['boil'], S['tire'], 0.07):
    n = int(0.04 * SR); tt = np.arange(n) / SR; f = 300 + rng.random() * 500; place(sfx, np.sin(2 * np.pi * f * (1 + tt * 8) * tt) * env(n, 0.001, 0.01), y + rng.random() * 0.05, 0.06)
# llanta que se derrite, bota que se dobla, pelota que hace "splat"
def squish(d, f0, f1):
    n = int(d * SR); tt = np.arange(n) / SR; f = np.linspace(f0, f1, n); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.01, d * 0.5) * (1 + 0.5 * np.sin(2 * np.pi * 30 * tt))
place(sfx, squish(0.5, 220, 90), T['llantas'] + 0.1, 0.18); place(sfx, squish(0.4, 160, 70), T['botas'] + 0.15, 0.18)
place(sfx, whoosh(0.3, 0.05, 0.2), T['jug'], 0.1); n = int(0.25 * SR); place(sfx, lp(noise(0.25), 0.08) * env(n, 0.001, 0.05) * 2, T['jug'] + 0.37, 0.4)
# "nada sirve": trombón triste (wah-wah descendente)
for i, m in enumerate([58, 57, 56, 55]):
    d = 0.22 if i < 3 else 0.6; n = int(d * SR); tt = np.arange(n) / SR; f = mid(m) * (1 + 0.012 * np.sin(2 * np.pi * 6 * tt) * (i == 3))
    s = sum(h * np.sin(2 * np.pi * f * (k + 1) * tt) for k, h in enumerate((1, 0.8, 0.6, 0.4, 0.25))) * env(n, 0.02, d * 0.7, 0.4)
    place(sfx, lp(s, 0.25) * np.minimum(1, (n - np.arange(n)) / (0.04 * SR)), T['nada'] + 0.05 + i * 0.24, 0.12)
# Santa Anna se va: viento y pasos lentos con la pata de palo
for i, y in enumerate(np.arange(S['leave'] + 0.1, S['ware'], 0.42)):
    n = int(0.06 * SR); place(sfx, np.sin(2 * np.pi * (900 if i % 2 else 380) * np.arange(n) / SR) * env(n, 0.001, 0.012), y, 0.12)
wind = lp(rng.standard_normal(N), 0.003) * 4 * ((t > S['leave']) & (t < S['ware'] + 1.5)); sfx += wind * 0.06
# almacén: eco grave
place(sfx, boom(2.0, 40), S['ware'], 0.25)
# farmacia: campanita de la puerta; centavo sobre el mostrador
for j, f in enumerate([2093, 2637, 2093]): place(sfx, bell(f, 0.8), S['pharm'] + 0.05 + j * 0.09, 0.06)
place(sfx, bell(3800, 0.5) + bell(5100, 0.5), T['cent2'] + 0.05, 0.12)
# idea de Adams: brillo mágico ascendente
for j, m in enumerate([74, 78, 81, 86, 90, 93]): place(sfx, bell(mid(m), 0.9), T['entiende'] + j * 0.06, 0.07)
# fin de Santa Anna: reloj lento
for y in np.arange(S['saEnd'] + 0.1, S['rich'] - 0.1, 0.5):
    n = int(0.04 * SR); place(sfx, hp(noise(0.04), 0.3) * env(n, 0.001, 0.006), y, 0.1)
# Adams rico: caja registradora y lluvia de monedas
place(sfx, bell(2600, 0.7) + bell(3300, 0.7), T['rico'] - 0.05, 0.14)
for i in range(18): place(sfx, bell(2200 + rng.random() * 2600, 0.25), S['rich'] + 0.1 + i * 0.06, 0.04)
# CHICLE: golpe de título; tiendita: ambiente moderno y campanita; ADAMS: golpe final
place(sfx, boom(0.8, 70), T['chicle'], 0.3)
place(sfx, bell(mid(88), 0.9), S['tienda'] + 0.1, 0.05)
place(sfx, boom(1.4, 50), T['adams'], 0.45); place(sfx, bell(mid(86), 1.6) + bell(mid(90), 1.6), T['adams'] + 0.02, 0.08)
fade = 1 - ramp(t, DUR - 0.6, DUR)
mix = (music + sfx) * fade; mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.5
with wave.open(out, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print('ok', DUR)
