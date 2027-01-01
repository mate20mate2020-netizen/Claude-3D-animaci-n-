"""Short "En este pueblo, si ese silbido suena cerca, estás a salvo" (El Silbón), por tramos, de noche en el pueblo costero realista.
Uso (desde town-story-engine): python3 ../herramientas/coreo_silbon.py <carpeta> <tiempos.json de voz_silbon.py>. Cámara del lado +y; +x es la izquierda de la pantalla. Dibujar con MODO_REAL=1."""
from coreo_base import *
import coreo_base
sys.path.insert(0, "bounce/render")
from silbon_huesos import POSE, BOCA, ESC, giros, base, mano, mundo

SALIDA = os.path.abspath(sys.argv[1]); TI = json.load(open(sys.argv[2])); CAN = TI["cancion"] - .30; GOLPE, BARRA = 2.19, 2.185     # CAN: segundo del video donde empezaría la canción
B = lambda b, u=0: CAN + GOLPE + BARRA * b + u
arranca(dict(a=0, b=1.2, c=2.3, d=5.2, e=6.3, f=7.85, g=9.2, h=10.6, i=11.83, j=13.9, k=16.45, l=17.62, m=18.88, n=20.0, o=21.48, p=22.72, q=TI["cancion"], r=B(0) - .10, s=B(1) - .10, t=B(2) - .10, u=31.16, v=32.45, w=B(4) - .95, x=TI["corte"], y=37.55, z=38.62, A=40.25, B=41.6, C=43.02, D=45.42, F=47.5, G=49.3, H=51.0, fin=TI["fin"]))
coreo_base.carpeta = carpeta = lambda k: k if k.islower() else "z" + k.lower()
PLA, NOC, POS = "costa_plaza", "costa_noche", {}
def lim(u): return min(1.0, max(0.0, u))
def mueve(T, prop, fn, vis=None, **k): obj(T, prop, (0, 0, 0), path=[[f / 24, *fn(f)] for f in range(T.n)], vis=vis, **k)      # fn -> x, y, yaw, z, cabeceo, tamaño
def noche(k, niebla=.5): T = Tramo(k, PLA, NOC); niebla and obj(T, "niebla#%.2f" % niebla, (0, 0, 0)); return T
def luz(T, x, y, z, w=60, col="#bcd0ff"): obj(T, "luz_suave#%s,%g" % (col, w), (x, y, z))
def corre(a, f0, f1, p0, p1, yaw, paso=3, tp=18, arms=(70, 34)): camina(a, f0, f1, p0, p1, yaw, pose(tp=tp, hn=-14, la=arms, ra=arms, ll=(3, 6), rl=(-3, 6)), paso)
JARRA = pose(tp=-2, hn=2, la=(-8, 40, 60), ra=(-8, 40, 60), ll=(3, 7), rl=(-3, 7)); MUESTRA = pose(tp=4, hn=2, la=(60, 40), ra=(60, 40), ll=(4, 8), rl=(-4, 8)); SEN_D = pose(tp=6, hn=2, la=(6, 14), ra=(84, 4, 8), ll=(4, 8), rl=(-6, 8))

# ---------------------------------------------------------------- el Silbón
def mez(a, b, u): a, b = {**POSE, **a}, {**POSE, **b}; return {k: a[k] + (b[k] - a[k]) * u for k in b}
def claves(K):
    """[(cuadro, pose, facilidad)] -> pose por cuadro."""
    def fn(f):
        A = K[0]
        for Q in K[1:]:
            if f < Q[0]: return mez(A[1], Q[1], EASE[Q[2]](lim((f - A[0]) / (Q[0] - A[0]))))
            A = Q
        return {**POSE, **A[1]}
    return fn
def sil(T, pf, x=0, y=0, yaw=0, z=0, s=1.0, sin_saco=False):
    """Silbón: pf(cuadro) -> pose; x, y, yaw, z pueden ser números o funciones del cuadro."""
    v = lambda q, f: q(f) if callable(q) else q; k = T.k if T.k.islower() else "z" + T.k.lower(); POS[k] = [{a: round(float(b), 2) for a, b in {**POSE, **pf(f)}.items()} for f in range(T.n)]; POS[k][0]["sin_saco"] = int(sin_saco)
    obj(T, f"silbon#{SALIDA}/poses.json:{k}", (0, 0, 0), path=[[f / 24, v(x, f), v(y, f), v(yaw, f), v(z, f), 0, s] for f in range(T.n)])
def gira(p, yaw): a = math.radians(yaw); return p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a), p[2]
def pisa(w, amp=26, rod=40, **k):
    """Paso de gigante: w = fase."""
    s, c = math.sin(w), math.cos(w); return dict(dict(tp=12, nn=-4, lsd=amp * s, lsi=-amp * s, rod=8 + rod * max(0, c), roi=8 + rod * max(0, -c), bsd=-20 * s, bsi=20 * s, cod=22, coi=22, brd=10, bri=10, tw=6 * s, ct=3 * c), **k)
VIVO = lambda p, a=1.0: (lambda f: dict({**POSE, **p(f)}, tp={**POSE, **p(f)}["tp"] + a * 1.6 * math.sin(f * .23), ng={**POSE, **p(f)}["ng"] + a * 2.2 * math.sin(f * .17 + 1)))      # respira: nunca queda congelado
def espejo(p):
    q = {**POSE, **p}; r = dict(q)
    for k in q:
        if k[-1] == "d" and k[:-1] + "i" in q: r[k], r[k[:-1] + "i"] = q[k[:-1] + "i"], q[k]
    for k in ("tr", "tw", "ct", "nt", "ng"): r[k] = -q[k]
    return r
PARA = dict(tp=8, nn=4, brd=10, bri=10, bsd=6, bsi=6, cod=18, coi=18, lsd=6, rod=8, lsi=-5, roi=6)
# baile propio: tres golpes y un silbido por compás (así está hecha la canción)
U = (0, .41, .83, 1.17, 1.90)
OLA = dict(tp=-4, tr=12, ct=-12, tw=-8, nt=12, ng=10, brd=150, bsd=10, cod=18, bri=32, bsi=-12, coi=70, lsd=34, lrd=16, rod=64, lsi=2, lri=14, roi=8)
ARRIBA = dict(tp=-8, nn=-10, brd=118, cod=62, btd=90, bri=118, coi=62, bti=90, bsd=10, bsi=10, lsd=26, rod=52, lsi=26, roi=52, lrd=18, lri=18)
SILBA = dict(tp=-15, nn=-18, tr=-7, ct=9, silba=1, brd=60, bsd=46, cod=112, btd=40, bri=70, bsi=-6, coi=12, lsd=10, rod=8, lsi=-12, lri=14, lrd=8, roi=24)
CARGA_ = dict(tp=24, nn=10, brd=22, bri=22, bsd=-20, bsi=-20, cod=50, coi=50, lsd=46, rod=90, lsi=40, roi=86, lrd=12, lri=12)
PATEA = dict(tp=-8, tr=-9, ct=6, nn=2, lsd=62, rod=14, pid=10, lsi=-4, roi=18, lri=10, brd=30, bsd=-34, cod=30, bri=40, bsi=72, coi=40)
CAVA = dict(tp=16, tr=7, tw=18, ng=-16, brd=34, bsd=66, cod=70, btd=30, bri=44, bsi=-40, coi=64, lsd=40, rod=70, lsi=-16, roi=26, lrd=12, lri=16)
MOV = ((OLA, espejo(OLA), ARRIBA, SILBA, CARGA_), (PATEA, espejo(PATEA), CAVA, espejo(SILBA), CARGA_), (espejo(OLA), OLA, ARRIBA, espejo(SILBA), CARGA_), (CAVA, espejo(CAVA), PATEA, SILBA, CARGA_), (espejo(PATEA), PATEA, ARRIBA, SILBA, CARGA_))
def golpe_(ts):
    """Segundo de la canción -> (compás, paso, segundos desde el golpe)."""
    v = ts - GOLPE; b = math.floor(v / BARRA); u = v - b * BARRA; i = max(j for j in range(5) if U[j] <= u + 1e-6); return int(b), i, u - U[i]
def baila(ts, desf=0):
    b, i, d = golpe_(ts); P = lambda b, i: MOV[(b + desf) % len(MOV)][i]; ant = P(b, i - 1) if i else P(b - 1, 4); e = EASE["back"](lim(d / (.20 if i < 3 else .30))); q = mez(ant, P(b, i), e); g = (13 if i < 3 else 0) * math.exp(-d / .13) * math.sin(min(1, d / .06) * 1.57)
    for l in "di": q["ls" + l] += g; q["ro" + l] += 2 * g
    if i == 3: q["tr"] += 7 * math.sin(d * 15.2); q["ct"] -= 7 * math.sin(d * 15.2); q["nt"] += 9 * math.sin(d * 15.2 + .6)
    q["salto"] = .9 * math.sin(math.pi * lim(d / .28)) * (i == 2) ; q["silba"] = max(0, min(1, q["silba"])); return q
# los demás bailan con los mismos golpes
RD = (pose(tp=-4, tr=-10, hl=10, la=(10, 150), ra=(-20, 40), ll=(40, 8), rl=(-4, 10)), pose(tp=-4, tr=10, hl=-10, la=(-20, 40), ra=(10, 150), ll=(-4, 10), rl=(40, 8)), pose(tp=-8, hn=-8, la=(10, 146), ra=(10, 146), ll=(14, 14), rl=(14, 14)), pose(tp=-12, hn=-12, tr=8, hl=8, la=(90, 20, 30), ra=(20, 90), ll=(12, 8), rl=(-10, 12)), pose(tp=24, hn=4, la=(-34, 16), ra=(-34, 16), ll=(34, 10), rl=(22, 10)))
RE = (pose(tp=8, tw=28, ht=-22, la=(96, 4), ra=(-50, 20), ll=(-18, 8), rl=(40, 8)), pose(tp=8, tw=-28, ht=22, la=(-50, 20), ra=(96, 4), ll=(40, 8), rl=(-18, 8)), pose(tp=-6, hn=-6, la=(60, 100), ra=(60, 100), ll=(10, 16), rl=(10, 16)), pose(tp=-10, hn=-10, tr=-8, hl=-8, la=(20, 90), ra=(90, 20, 30), ll=(-10, 12), rl=(12, 8)), RD[4])
RF = (pose(tp=6, tr=-9, la=(70, 50), ra=(70, 50), ll=(60, 6), rl=(-6, 6)), pose(tp=6, tr=9, la=(70, 50), ra=(70, 50), ll=(-6, 6), rl=(60, 6)), RD[2], RE[3], RD[4])
def bailan(T, a, m, x, y, yaw=0, f0=0, t0=None, giro=True):
    for f in range(f0, T.n + 2):
        ts = CORTES[T.k] / 24 + f / 24 - CAN; b, i, d = golpe_(ts); ant, P = (m[i - 1] if i else m[4]), m[i]; e = EASE["back"](lim(d / (.20 if i < 3 else .30))); q = {c: ant[c] + (P[c] - ant[c]) * e for c in P}
        if i == 3: q["torso.roll"] += 8 * math.sin(d * 15.2); q["head.tilt"] -= 8 * math.sin(d * 15.2)
        a.k(f, q, "lin", x=x, y=y, yaw=yaw + (360 * EASE["io"](lim(d / .65)) if giro and i == 3 and b % 2 else 0), z=.75 * math.sin(math.pi * lim(d / .26)) * (i < 3))
    return a
def luces(T, w=1.0): obj(T, "luces_baile#%g,%s" % (w, "-".join(str(max(0, round((B(b, u) - CORTES[T.k] / 24) * 24))) for b in range(-1, 6) for u in U[:3] + (1.9,) if -.01 <= B(b, u) - CORTES[T.k] / 24 <= 4) or "0"), (0, 0, 0))
def parl(T, x=3.3, y=3.4, yaw=-14, s=1.0): obj(T, "parlante#9.95", (x, y, 0), yaw, s)
def sd(T): return lambda f, d=0: baila((CORTES[T.k] + f) / 24 - CAN, d)
def alcalde(T, cara="joy", **p): return pon(T, "mayor", cara, **p)
def abuela(T, cara="joy", **p): return pon(T, "abuela", cara, ABU, **p)

# a, b: el silbido viral: viene caminando entre la niebla y silba
T = noche("a", .6); v = .30; PA = 14; sil(T, lambda f: pisa(f * math.pi / PA + .6, silba=.5 + .5 * math.sin(f * .55), nn=2), 0, lambda f: -4.4 + v * f); luz(T, 1.5, 7, 8.5, 170); T.c(0, (1.1, 10.8, 1.8), (0, 0, 6.5), 42, -4).c(T.n - 1, (.2, 18.4, 2.0), (0, 0, 5.7), 42, 0, "lin"); T.tiembla = [(7, 4, .07), (21, 4, .1)]
T = noche("b", .5); ALZA = dict(PARA, nn=40, tp=14, silba=.3); MIRA = dict(PARA, nn=-8, tp=6, silba=1); sil(T, VIVO(claves([(0, ALZA, "io"), (13, MIRA, "back")])), 0, 0, 0); luz(T, 1.6, 5.2, 9.0, 75); T.c(0, (.9, 9.6, 8.6), (0, 0, 9.5), 42, 0).c(T.n - 1, (.2, 6.3, 9.0), (0, 0, 9.6), 42, 0, "io")

# c: "En este pueblo, si ese silbido suena cerca," (le silba en la oreja y Pacu ni se inmuta) / d: "estás a salvo."
def al_oido(f, f0=5): u = EASE["io"](lim((f - f0) / 12)); return mez(dict(PARA, silba=1), dict(tp=74, nn=-52, nt=-4, brd=16, bsd=34, cod=30, bri=14, bsi=20, coi=40, lsd=78, rod=112, lsi=36, roi=104, silba=.7 + .3 * math.sin(f * .5)), u)
WY = -62; bx, by, bz = gira(mundo(al_oido(99), "cabeza", BOCA), WY); PX, PY = 1.5, 2.0; SX, SY = PX - 1.25 - bx, PY - .1 - by
T = noche("c", .45); sil(T, VIVO(al_oido, .5), SX, SY, WY); p = pon(T, "pacu", "happy", x=PX, y=PY, yaw=-4); p.k(0, JARRA); habla(p, 3, T.n + 6, JARRA, .8); p.caras = [(0, "happy")]; f1 = q(T, 3.8); p.caras += [(f1, "sus"), (f1 + 10, "smug")]; print("boca a", round(bz, 2)); luz(T, 0, 9, 7, 90); luz(T, .2, 4.2, 6.6, 26)
T.c(0, (.4, 23.0, 4.4), (-.5, 0, 5.3), 42, 0).c(20, (.3, 21.0, 4.2), (-.3, 0, 4.9), 42, 0, "io").c(T.n - 1, (.5, 15.0, 4.6), (.3, 1, 4.9), 42, 0, "io")
T = noche("d", .45); sil(T, VIVO(lambda f: dict(mez(al_oido(99), dict(PARA, tp=26, nn=10 + 9 * math.sin(f * .6), nt=8, silba=0), EASE["io"](lim(f / 9))))), SX - .4, SY - .4, -32); p = pon(T, "pacu", "joy", x=PX - .2, y=PY + .6, yaw=-4); OK_ = pose(tp=-4, hn=-4, la=(8, 20), ra=(118, 14, 10), ll=(4, 8), rl=(-4, 8)); p.k(0, JARRA).k(6, OK_, "back"); quieto(p, 10, T.n + 6, OK_); luz(T, 0, 9, 7, 90)
T.c(0, (.5, 19.6, 4.6), (.1, 0, 5.3), 42, 0).c(T.n - 1, (.4, 18.0, 4.6), (.1, 0, 5.4), 42, 0, "io")

# e: "Pero si suena lejos…" / f: "está atrás tuyo."
TIE = pose(tp=10, hn=4, la=(70, -6, 30), ra=(70, -6, 30), ll=(3, 4), rl=(-3, 4))
def tiembla_p(p, f0, f1, base=TIE, a=1.0, mira=lambda f: 0, **k): [p.k(f, dict(base, **{"torso.roll": a * 2.2 * (-1) ** (f // 2), "head.turn": mira(f), "head.tilt": -a * 2 * (-1) ** (f // 2)}), "lin", **k) for f in range(f0, f1)]
T = noche("e", .75); p = pon(T, "pacu", "worried", x=0, y=3.0); tiembla_p(p, 0, T.n + 2, mira=lambda f: 38 * math.sin(f * .19)); p.caras = [(0, "shock"), (16, "worried")]; luz(T, 1.5, 9, 6, 60); T.c(0, (.4, 13.2, 3.9), (0, 2, 3.7), 42, 0).c(T.n - 1, (0, 11.2, 4.0), (0, 2, 3.9), 42, 0, "io")
AGA = dict(tp=70, nn=20, lsd=100, rod=140, lsi=96, roi=138, lrd=8, lri=8, brd=10, bri=10, bsd=40, bsi=40, cod=60, coi=60); ACE = dict(tp=14, nn=14, brd=66, bri=66, bsd=30, bsi=30, cod=66, coi=66, btd=46, bti=46, mad=10, mai=10, lsd=10, rod=16, lsi=8, roi=14, lrd=8, lri=8, silba=.2)
def asoma(T, t0=2, t1=17, y=-2.2): sil(T, VIVO(claves([(0, AGA, "io"), (t0, AGA, "io"), (t1, ACE, "out")])), 0, y, 0)
T = noche("f", .75); asoma(T); p = pon(T, "pacu", "worried", x=0, y=3.0); tiembla_p(p, 0, T.n + 2, a=1.2); p.caras = [(0, "worried"), (16, "terror")]; luz(T, 2, 8, 9, 130); T.c(0, (0, 12.0, 3.8), (0, 2, 4.0), 42, 0).c(18, (.2, 21.5, 2.6), (0, 0, 5.6), 42, 0, "io").c(T.n - 1, (.1, 20.4, 2.6), (0, 0, 5.8), 42, 0, "lin"); T.tiembla = [(12, 12, .12)]

# g: "Es El Silbón." / h: "Mide tres metros" / i: "y lleva una bolsa llena de huesos."
T = noche("g", .6); f1 = q(T, 9.82); sil(T, VIVO(claves([(0, dict(PARA, nn=34, tp=18), "io"), (f1 - 3, dict(PARA, nn=30, tp=16), "io"), (f1 + 4, dict(PARA, nn=-4, nt=13, tp=10, silba=.6, brd=24, bri=24, cod=50, coi=50), "back")])), 0, 0, 0); luz(T, -2.2, 6, 7, 110); luz(T, 2.5, -2.5, 11, 120, "#7fa2ff"); T.c(0, (-.7, 12.5, 4.6), (0, 0, 8.2), 42, 5).c(f1 + 2, (-.5, 10.6, 5.4), (0, 0, 8.7), 42, 2, "io").c(T.n - 1, (-.2, 7.6, 7.2), (0, 0, 9.3), 42, 0, "io"); T.tiembla = [(f1 + 2, 10, .12)]
T = noche("h", .4); sil(T, VIVO(lambda f: dict(tp=-2, nn=-4, ng=-14, brd=9, bri=9, cod=8, coi=8, lsd=2, rod=3, lsi=-2, roi=2)), -.5, 0, 4); obj(T, "metro", (-3.5, .3, 0), 0); p = pon(T, "pacu", "shock", x=3.0, y=1.6, yaw=14); p.k(0, QUIETO).k(6, dict(SUSTO, **{"head.nod": -28.0, "head.turn": 14.0}), "back", z=.5).k(10, dict(SUSTO, **{"head.nod": -28.0, "head.turn": 14.0}), "in", z=0); quieto(p, 13, T.n + 6, dict(SUSTO, **{"head.nod": -28.0, "head.turn": 14.0})); luz(T, 1, 10, 8, 150); T.c(0, (.2, 27.0, 2.2), (-.1, 0, 4.6), 42, 0).c(T.n - 1, (0, 26.0, 2.0), (-.1, 0, 5.5), 42, 0, "io")
T = noche("i", .5); f1 = q(T, 13.05); w_ = lambda f: f * math.pi / 13 + .3; sil(T, lambda f: dict(pisa(w_(f), 9, 20), tp=12, ng=-38 * EASE["io"](lim((f - f1) / 9)), nn=4), .2, lambda f: 2.4 - .05 * f, 180 - 24, 0); luz(T, 2, 10, 8, 130); T.c(0, (1.0, 16.5, 6.0), (.4, 2, 6.2), 42, 0).c(T.n - 1, (-.2, 10.2, 6.9), (.2, 0, 6.9), 42, 0, "io"); T.tiembla = [(f, 3, .05) for f in (8, 21, 34, 47)]

# j: "Anoche lo escuché lejos." (se oye, lejos) / k: "Muy lejos."
OYE = pose(tp=6, tr=5, hl=12, hn=-2, la=(20, 118, 20), ra=(8, 12), ll=(4, 8), rl=(-4, 8))
T = noche("j", .6); f1 = q(T, TI["lejano"]); p = pon(T, "pacu", "neutral", x=0, y=2.0); camina(p, 0, 20, (2.6, 1.0), (.1, 2.0), 46, pose(tp=3, la=(6, 9), ra=(6, 9), ll=(3, 6), rl=(-3, 6)), 7); p.k(26, QUIETO, "io", yaw=4); quieto(p, 29, f1 - 1, QUIETO); p.k(f1 + 5, OYE, "back"); [p.k(f, dict(OYE, **{"head.turn": 26 * math.sin((f - f1) * .22)}), "io") for f in range(f1 + 8, T.n + 5, 4)]; p.caras = [(0, "neutral"), (f1 + 1, "shock"), (f1 + 16, "worried")]; luz(T, 1.5, 9, 6, 70); T.c(0, (1.2, 17.6, 4.0), (.9, 1, 3.8), 42, 0).c(24, (.3, 15.6, 3.8), (.1, 1, 3.8), 42, 0, "io").c(T.n - 1, (0, 11.4, 4.0), (0, 2, 4.0), 42, 0, "io")
T = noche("k", .55); p = pon(T, "pacu", "worried", x=1.5, y=5.0, yaw=-6); tiembla_p(p, 0, T.n + 2, a=.9); p.caras = [(0, "worried"), (15, "shock")]; sil(T, VIVO(lambda f: dict(PARA, silba=.5 + .5 * math.sin(f * .5))), -1.9, -6.5, 8); luz(T, -1.5, -1.5, 9.5, 150); luz(T, 2, 11, 6, 50); T.c(0, (.2, 17.5, 3.8), (-.1, 0, 4.7), 42, 0).c(T.n - 1, (.1, 15.9, 3.8), (-.1, 0, 4.8), 42, 0, "io")

# l: "Me di vuelta…" / m: "y ahí estaba."
T = noche("l", .6); p = pon(T, "pacu", "worried", x=-.3, y=2.0, yaw=58); f1 = 7; tiembla_p(p, 0, f1, a=1.2); [p.k(f, dict(TIE, **{"torso.roll": 2.4 * (-1) ** (f // 2), "head.turn": -24 * math.sin(math.pi * lim((f - f1) / 18)), "lleg.swing": 14 * math.sin(f * .7), "rleg.swing": -14 * math.sin(f * .7)}), "lin", yaw=58 - 116 * EASE["io"](lim((f - f1) / 17))) for f in range(f1, T.n + 2)]; p.caras = [(0, "worried"), (21, "shock")]; luz(T, 1.5, 9, 6, 70); T.c(0, (-.4, 13.6, 3.9), (-.4, 1, 3.8), 42, 0).c(T.n - 1, (.5, 12.0, 4.0), (.4, 1, 4.0), 42, 0, "io")
CARA = dict(tp=46, nn=-22, ng=4, brd=70, bri=52, bsd=10, bsi=34, cod=60, coi=60, btd=30, bti=30, mad=14, mai=14, lsd=40, rod=58, lsi=20, roi=52, silba=.5)
T = noche("m", .6); sil(T, VIVO(claves([(0, dict(PARA, tp=-4, brd=90, bri=90, cod=40, coi=40), "io"), (8, CARA, "back")])), 1.9, -.6, 30); p = pon(T, "pacu", "scream", x=-1.5, y=3.0, yaw=-14); E1 = dict(SUSTO, **{"torso.pitch": -18.0, "head.nod": -8.0, "head.turn": -12.0, "larm.swing": 20.0, "rarm.swing": 20.0}); p.k(0, TIE).k(6, E1, "back", z=1.2).k(11, E1, "in", z=0, x=-1.9); [p.k(f, dict(E1, **{"larm.raise": 84.0 + 16 * (-1) ** (f // 2), "rarm.raise": 84.0 - 16 * (-1) ** (f // 2)}), "lin") for f in range(13, T.n + 4, 2)]; p.caras = [(0, "shock"), (4, "scream")]; luz(T, .5, 10, 7, 150)
T.c(0, (-.3, 20.0, 3.4), (-.2, 0, 5.2), 42, 0).c(8, (-.1, 20.4, 3.2), (0, 0, 5.2), 42, -3, "out").c(T.n - 1, (0, 18.2, 3.4), (0, 0, 5.3), 42, -3, "lin"); T.tiembla = [(4, 14, .3)]

# n: "Abrió la bolsa…" / o: "metió la mano…" / p: "¡Y sacó un parlante!"
AB0 = dict(tp=44, nn=2, brd=14, bri=14, bsd=34, bsi=34, cod=34, coi=34, lsd=34, rod=52, lsi=28, roi=48, lrd=16, lri=16); AB1 = dict(AB0, brd=46, bri=46, bsd=46, bsi=46, tp=40); hm = (mano(AB0, "d") + mano(AB0, "i")) / 2; SACO = (0, hm[1] + .1, 0)
def testigo(T, x=-2.9, y=3.0, yaw=-22, cara="terror"): p = pon(T, "pacu", cara, x=x, y=y, yaw=yaw); tiembla_p(p, 0, T.n + 2, a=.9, mira=lambda f: -14); return p
T = noche("n", .5); f1 = q(T, 20.45); sil(T, VIVO(claves([(0, dict(AB0, tp=30, nn=-6), "io"), (f1, AB0, "io"), (f1 + 7, AB1, "back")])), .9, 0, 0, sin_saco=True); obj(T, "saco_huesos", (.9, SACO[1], 0), 4, 1.15, vis=[(0, True), ((f1 + 2) / 24, False)]); obj(T, "saco_huesos#abierto", (.9, SACO[1], 0), 4, 1.15, vis=[(0, False), ((f1 + 2) / 24, True)]); testigo(T); luz(T, 1, 10, 7, 130)
T.c(0, (.2, 20.5, 5.2), (-.4, 0, 4.9), 42, 0).c(T.n - 1, (.1, 17.4, 5.6), (-.2, 0, 4.7), 42, 0, "io")
def busca(f): return dict(AB0, tp=60 + 3 * math.sin(f * .5), nn=-16, tr=-4, brd=12, bsd=58 + 6 * math.sin(f * .9), cod=6, bri=34, bsi=46, coi=40, tw=10)
hb = mano(busca(0), "d", 1.5)
T = noche("o", .45); sil(T, claves([(0, AB1, "io"), (7, busca(7), "io")] + [(f, busca(f), "lin") for f in range(8, T.n + 1)]), -hb[0], 0, 0, sin_saco=True); mueve(T, "saco_huesos#abierto", lambda f: (.10 * math.sin(f * 1.7) * (f > 6), hb[1] - .05, 4 + 4 * math.sin(f * 1.1) * (f > 6), 0, 0, 1.15)); luz(T, 1.5, 8.5, 6.5, 90); T.c(0, (.9, 16.5, 5.6), (-.4, 1, 4.9), 42, 0).c(T.n - 1, (.5, 14.4, 6.0), (-.4, 1, 4.8), 42, 0, "io"); T.tiembla = [(8, 24, .03)]
SACA = dict(tp=-10, nn=-14, tr=4, brd=146, bsd=12, cod=10, bri=52, bsi=-10, coi=40, lsd=12, rod=14, lsi=-12, roi=14, lrd=12, lri=12, silba=.8); f1 = 6; psac = claves([(0, busca(0), "io"), (2, dict(busca(0), tp=66), "io"), (f1 + 2, SACA, "back"), (29, dict(SACA, tr=4, bsd=16), "io")])
T = noche("p", .4); PX_ = -.2; sil(T, psac, PX_, 0, 0, sin_saco=True); obj(T, "saco_huesos#abierto", (PX_ + hb[0], hb[1], 0), 4, 1.15); hp = lambda f: mano(psac(f), "d", .5); mueve(T, "parlante#9.95", lambda f: (PX_ + .1 + hp(f)[0], hp(f)[1] + .25, 0, hp(f)[2] - 2.2 * (.5 + .75 * lim((f - 2) / 5)), 0, .5 + .75 * lim((f - 2) / 5)), vis=[(0, False), (3 / 24, True)]); p = testigo(T, -3.3, 3.0, -20, "terror"); p.keys = [k for k in p.keys if k[0] < f1]; p.k(f1 + 4, dict(SUSTO, **{"head.nod": -20.0, "head.turn": -12.0}), "back", z=.8).k(f1 + 8, dict(SUSTO, **{"head.nod": -20.0, "head.turn": -12.0}), "in", z=0); quieto(p, f1 + 11, T.n + 6, dict(SUSTO, **{"head.nod": -20.0, "head.turn": -12.0})); p.caras = [(0, "terror"), (f1 + 1, "shock")]
luz(T, 1, 10, 8, 150); T.e(f1, "chispas", pos=(PX_ + hp(10)[0], 1.4, 9.6), s=2.6, frames=14, n=16, seed=4); T.c(0, (.3, 19.0, 4.4), (-.2, 0, 4.6), 42, 0).c(f1 + 3, (.2, 27.0, 3.0), (0, 0, 7.0), 42, 0, "io").c(T.n - 1, (0, 25.8, 3.2), (0, 0, 7.1), 42, 0, "lin"); T.tiembla = [(f1, 9, .2)]

# q: entra la canción: apoya el parlante y mueve la cabeza (silbido del remix)
T = noche("q", .35); AP = dict(tp=46, tr=10, tw=-16, nn=-10, brd=26, bsd=44, cod=12, bri=30, bsi=-20, coi=40, lsd=40, rod=60, lsi=8, roi=40, lrd=16); f1 = 9; cab = lambda f: dict(PARA, tp=4 + 5 * math.sin(f * .63), nn=8 * math.sin(f * .63 + 1), nt=13 * math.sin(f * .315), tr=5 * math.sin(f * .315), silba=.7 + .3 * math.sin(f * .8), lsd=12 + 10 * max(0, math.sin(f * .63)), rod=18 + 20 * max(0, math.sin(f * .63)), cod=36, coi=36, brd=16 + 6 * math.sin(f * .63), bri=16 - 6 * math.sin(f * .63))
sil(T, lambda f: mez(AP, cab(f), EASE["io"](lim((f - 7) / 7))) if f < T.n - 8 else mez(cab(T.n - 8), CARGA_, EASE["io"](lim((f - T.n + 8) / 7))), .3, 0, 0); hq = mano(AP, "d"); mueve(T, "parlante#9.95", lambda f: (2.5, 3.4, -14, max(0, 1.6 * (1 - f / 5)) + .25 * abs(math.sin(max(0, f - 5) * .8)) * math.exp(-max(0, f - 5) * .4), 0, 1.0)); p = pon(T, "pacu", "shock", x=-3.0, y=2.4, yaw=-16); CONF = pose(tp=2, hl=14, hn=-8, la=(10, 20), ra=(10, 20), ll=(3, 7), rl=(-3, 7)); p.k(0, SUSTO).k(12, SUSTO).k(20, CONF, "io"); quieto(p, 23, T.n + 6, CONF); p.caras = [(0, "shock"), (16, "sus")]; luz(T, 1, 11, 8, 130); T.c(0, (.2, 24.6, 3.0), (0, 0, 4.9), 42, 0).c(T.n - 1, (.1, 22.6, 3.4), (0, 0, 5.3), 42, 0, "io"); T.polvo(5, (2.5, 4.2, .3))

# r, s: baile sin voz / t: "Bailó él." / u: "Bailó el alcalde." / v: "¡Bailó hasta mi abuela!" / w: bailan todos
T = noche("r", .3); luces(T, 1.2); parl(T, 2.5, 3.4); sil(T, sd(T), .2, 0, lambda f: (lambda b, i, d: 0)(*golpe_((CORTES["r"] + f) / 24 - CAN))); p = pon(T, "pacu", "sus", x=-3.1, y=1.6, yaw=-16); [p.k(f, dict(CONF, **{"head.nod": -14.0 + 7 * (h % 2), "head.tilt": 10.0 * (-1) ** h}), "io") for h, f in enumerate(range(0, T.n + 5, 5))]; p.caras = [(0, "sus"), (34, "happy")]; luz(T, 0, 12, 8, 90); T.c(0, (0, 25.5, 2.6), (0, 0, 5.4), 42, 0).c(T.n - 1, (.3, 23.0, 2.8), (.1, 0, 5.5), 42, 0, "lin"); T.tiembla = [(round(a * 24) + 2, 3, .12) for a in U[:3]]
T = noche("s", .3); luces(T, 1.2); parl(T, 3.0, 2.4, -18); sil(T, lambda f: sd(T)(f), 1.1, -.6, 0); p = bailan(T, pon(T, "pacu", "joy"), RD, -2.3, 3.0); p.caras = [(0, "joy")]; luz(T, 0, 12, 8, 90); T.c(0, (-1.2, 20.5, 2.4), (-.2, 0, 5.3), 42, 4).c(T.n - 1, (.9, 20.5, 2.8), (-.1, 0, 5.3), 42, -4, "io"); T.tiembla = [(round(a * 24) + 2, 3, .12) for a in U[:3]]
T = noche("t", .3); luces(T, 1.1); sil(T, lambda f: sd(T)(f), 0, 0, 0); luz(T, 1, 9, 8, 90); T.c(0, (.5, 17.0, 4.0), (0, 0, 6.4), 42, 0).c(T.n - 1, (-.2, 14.4, 5.0), (0, 0, 7.0), 42, 0, "io")
T = noche("u", .3); luces(T, 1.1); sil(T, lambda f: sd(T)(f), -2.1, -3.4, 0); m = bailan(T, alcalde(T), RE, .9, 3.2, giro=False); luz(T, 1, 11, 6, 70); T.c(0, (.7, 16.0, 3.0), (.2, 1, 4.0), 42, 0).c(T.n - 1, (.4, 14.2, 3.2), (.3, 1, 4.1), 42, 0, "io")
T = noche("v", .3); luces(T, 1.1); sil(T, lambda f: sd(T)(f), 1.9, -3.6, 0); a = bailan(T, abuela(T), RF, -.7, 3.6); m = bailan(T, alcalde(T), RE, -3.1, -.8, giro=False); luz(T, 0, 11, 6, 70); T.c(0, (-1.0, 15.0, 2.6), (-.4, 1, 3.9), 42, 0).c(T.n - 1, (-.4, 13.4, 3.0), (-.4, 1, 4.0), 42, 0, "io")
T = noche("w", .3); luces(T, 1.3); sil(T, lambda f: sd(T)(f), 0, -1.2, 0); bailan(T, pon(T, "pacu", "joy"), RD, -2.9, 2.6, giro=False); bailan(T, alcalde(T), RE, 2.9, 2.6, giro=False); bailan(T, abuela(T), RF, 0, 4.4, giro=False); luz(T, 0, 13, 8, 90); T.c(0, (1.4, 25.5, 3.0), (0, 0, 5.2), 42, 4).c(T.n - 1, (-1.0, 23.4, 3.4), (0, 0, 5.2), 42, -3, "io"); T.tiembla = [(round((B(4, a) - CORTES["w"] / 24) * 24) + 2, 3, .14) for a in U[:3]]

# x: se corta la música: "¿Pero sabés quién más viene" / y: "cuando silbás?"
T = noche("x", .45); CONG = dict(ARRIBA, lsd=14, rod=24, lsi=14, roi=24); sil(T, VIVO(claves([(0, CONG, "io"), (9, CONG, "io"), (19, dict(PARA, ng=30, nn=6, brd=40, bri=40, cod=70, coi=70), "io")]), .6), 0, -1.2, 0); f1 = 8
for n, fn, x, y, d in (("pacu", lambda: pon(T, "pacu", "joy", x=-2.9, y=2.6), -2.9, 2.6, 0), ("mayor", lambda: alcalde(T, x=2.9, y=2.6), 2.9, 2.6, 3), ("abuela", lambda: abuela(T, x=0, y=4.4), 0, 4.4, 5)):
    a = fn(); a.k(0, RD[2]).k(f1 + d, RD[2]).k(f1 + d + 7, dict(QUIETO, **{"head.turn": 28.0, "torso.twist": 8.0, "head.nod": 4.0}), "io"); quieto(a, f1 + d + 10, T.n + 6, dict(QUIETO, **{"head.turn": 28.0, "torso.twist": 8.0, "head.nod": 4.0})); a.caras = [(0, "joy"), (f1 + d - 2, "neutral"), (f1 + d + 8, "worried"), (T.n - 8 + d // 2, "shock")]
luz(T, 1, 12, 8, 110); T.c(0, (-1.0, 23.4, 3.4), (0, 0, 5.2), 42, 0).c(T.n - 1, (-.2, 19.0, 4.0), (-.1, 0, 5.2), 42, 0, "io"); T.tiembla = [(24, 20, .05)]
RAZA = ("c58a50", "6b4a33", "e6d3b0", "2f2a2a", "a9714a", "d9d4cc", "8a5a38", "3e3430", "c9a06a", "b8b0a6")
def perro(T, i, fn, v=.95, s=1.0, **k): mueve(T, "perro#%s,%g,%g" % (RAZA[i % 10], v, i * 1.3), fn, **k)
T = noche("y", .5); sil(T, VIVO(lambda f: dict(PARA, nn=-6, tp=6, nt=8 * math.sin(f * .3), silba=1, brd=14, bri=14)), 0, 0, 0)
for i, (x, y, d) in enumerate(((2.3, 1.6, 2), (-2.2, 1.8, 6), (2.9, 3.8, 10), (-2.8, 4.1, 13))):
    sg = 1 if x > 0 else -1; u_ = lambda f, d=d: EASE["out"](lim((f - d) / 9)); perro(T, i, lambda f, x=x, y=y, sg=sg, u_=u_: (x + sg * 6 * (1 - u_(f)), y, sg * (92 + 46 * u_(f)), .5 * abs(math.sin(f * .55)) * (1 - .6 * u_(f)), 14 * u_(f), 1.05), .9 if i > 1 else .6)
luz(T, 1.5, 9, 8, 120); T.c(0, (.3, 14.5, 7.4), (0, 0, 8.0), 42, 0).c(5, (.3, 15.5, 6.8), (0, 0, 7.4), 42, 0, "io").c(T.n - 1, (.1, 21.0, 4.0), (0, 0, 5.5), 42, 0, "io")
# z: "¡Todos los perros del pueblo!" / A: "¡Y él con una bolsa" / B: "llena de huesos!"
T = noche("z", .35)
for i, (x, y, s) in enumerate(((0, -3, 1.15), (2.1, -4.4, 1.0), (-2.2, -4.0, 1.2), (3.9, -6.5, .95), (-4.0, -6.8, 1.05), (.9, -7.2, 1.25), (-1.2, -8.2, .9), (2.8, -9.6, 1.1), (-3.0, -10.2, 1.0), (.2, -11.5, 1.1))): perro(T, i, lambda f, x=x, y=y, s=s, i=i: (x + .25 * math.sin(f * .2 + i), y + 1.6 + .28 * f, 4 * math.sin(f * .3 + i), .75 * abs(math.sin(f * .475 + i * 1.3)) * s, 7 * math.sin(f * .95 + i), s), .95)
[T.polvo(f, (x, -4 + .3 * f, .3)) for f in range(3, T.n, 8) for x in (-2, 2)]; luz(T, 1, 13, 6, 150); T.c(0, (.5, 14.0, 1.7), (0, 0, 2.6), 46, -2).c(T.n - 1, (0, 19.6, 2.0), (0, 4, 2.3), 46, 0, "lin"); T.tiembla = [(0, T.n, .07)]
T = noche("A", .4); AY = dict(tp=-10, nn=-8, silba=1, brd=70, bri=70, bsd=40, bsi=40, cod=100, coi=100, btd=60, bti=60, lsd=6, rod=16, lsi=6, roi=16); f1 = 9; sil(T, VIVO(claves([(0, dict(PARA, tp=6, tw=-20, ng=-50, nn=12), "io"), (f1, dict(PARA, tp=6, tw=-20, ng=-50, nn=12), "io"), (f1 + 6, AY, "back")]), 1.5), 0, -.6, -8)
for i, (x, y, w) in enumerate(((3.3, 1.2, 62), (-3.4, 1.2, -62), (3.0, 4.2, 118), (-3.1, 4.4, -118), (4.4, -2.0, 50), (-4.4, -1.8, -50))): perro(T, i, lambda f, x=x, y=y, w=w, i=i: (x, y, w, .35 * abs(math.sin(f * .45 + i)), -8, 1.05), 0)
luz(T, 1, 11, 8, 130); T.c(0, (.4, 23.0, 4.4), (0, 0, 5.6), 42, 0).c(f1 + 4, (.2, 21.0, 4.2), (0, 0, 5.6), 42, 0, "io").c(T.n - 1, (0, 19.0, 4.2), (0, 0, 5.8), 42, 0, "io"); T.tiembla = [(f1 + 2, 10, .1)]
T = noche("B", .35); v = .46; sil(T, lambda f: dict(pisa(f * math.pi / 7, 46, 66, tp=-8 + 6 * math.sin(f * .9)), brd=140 + 20 * math.sin(f * .9), bri=140 - 20 * math.sin(f * .9), cod=30, coi=30, silba=1, nn=-4, nt=8 * math.sin(f * .45), salto=.5 * abs(math.sin(f * math.pi / 7))), 0, lambda f: -4 + v * f, 0)
for i, (x, y, s) in enumerate(((1.9, -7.2, 1.0), (-2.0, -7.6, 1.15), (3.4, -9.4, 1.1), (-3.5, -9.6, 1.0), (.2, -9.8, 1.1), (1.8, -12, .95), (-1.9, -12.4, 1.1))): perro(T, i, lambda f, x=x, y=y, s=s, i=i: (x, y + v * f, 0, .8 * abs(math.sin(f * .5 + i)) * s, 7 * math.sin(f + i), s), 1.0)
[T.polvo(f, (x, -5 + v * f, .3)) for f in range(3, T.n, 7) for x in (-1, 1)]; obj(T, "luz_suave#bcd0ff,150", (0, 0, 0), path=[[f / 24, 1, 8 + v * f, 7, 0, 0, 1] for f in range(T.n)]); T.props[-1]["path"] = [[f / 24, 1, 8 + v * f, 0, 7, 0, 1] for f in range(T.n)]; T.c(0, (.5, 18.0, 2.6), (0, 0, 5.0), 44, 0).c(T.n - 1, (0, 17.0 + v * T.n, 2.6), (0, v * T.n, 4.8), 44, 0, "lin"); T.tiembla = [(0, T.n, .09)]

# C: "Ahora El Silbón vive arriba de un árbol." / D: "Y todas las noches pide ayuda…" / F: "silbando."
SENT = dict(tp=18, nn=6, lsd=84, lsi=80, rod=86, roi=92, lrd=10, lri=12, brd=36, bri=36, bsd=20, bsi=20, cod=84, coi=84, silba=0); RAMA = 7.25
def zsen(p): return RAMA - mundo(p, "cadera", (0, -.3, -1.9))[2] + {**POSE, **p}["salto"]
def enarbol(T, pf, x=0, yaw=0): obj(T, "arbol_silbon", (0, -3.0, 0), 0); sil(T, pf, x, -2.95, yaw, lambda f: zsen(pf(f)))
def patea(f): return dict(SENT, rod=86 + 16 * math.sin(f * .28), roi=92 - 16 * math.sin(f * .28), ng=16 * math.sin(f * .16), nn=16)
T = noche("C", .4); enarbol(T, VIVO(patea))
for i, (x, y, w) in enumerate(((2.6, .8, 152), (-2.5, 1.0, -150), (.4, 2.0, 176), (4.3, -1.0, 110), (-4.3, -1.2, -110))): perro(T, i, lambda f, x=x, y=y, w=w, i=i: (x, y, w, 1.5 * abs(math.sin(f * .24 + i * 1.1)), 30, 1.0), .0)
luz(T, 1, 9, 10, 190); luz(T, 0, 11, 3, 70); T.c(0, (.9, 20.0, 2.2), (0, -2, 4.0), 44, 0).c(26, (.4, 25.0, 3.6), (0, -2, 7.2), 44, 0, "io").c(T.n - 1, (.1, 23.5, 4.0), (0, -2, 7.6), 44, 0, "io")
T = noche("D", .35); SOS = lambda f: dict(SENT, tp=8, nn=4, nt=10 * math.sin(f * .2), brd=140, bsd=12, cod=36 + 30 * math.sin(f * .45), btd=90, silba=0, rod=86 + 8 * math.sin(f * .2)); enarbol(T, VIVO(SOS)); luz(T, 1.5, 6, 12, 150); luz(T, -3, 3, 15, 70, "#7fa2ff"); T.c(0, (1.4, 15.5, 8.2), (.2, -2, 10.4), 42, 0).c(T.n - 1, (-.6, 13.4, 9.2), (0, -2, 11.0), 42, 0, "io")
T = noche("F", .35); f1 = q(T, TI["silbido2"]); sil_ = claves([(0, dict(SENT, nn=12), "io"), (f1 - 5, dict(SENT, nn=14, tp=22), "io"), (f1, dict(SENT, tp=4, nn=-12, nt=6, silba=1), "back"), (f1 + 20, dict(SENT, tp=2, nn=-16, nt=-8, silba=1), "io")]); enarbol(T, VIVO(sil_)); luz(T, 1.6, 3.5, 12.5, 90); T.c(0, (.9, 7.6, 11.2), (0, -2, 12.3), 42, 0).c(T.n - 1, (.1, 4.2, 12.0), (0, -2, 12.9), 42, 0, "io")

# G: "¿Vos lo escuchás cerca…" / H: "o lejos?" (se levanta atrás y vuelve a empezar)
T = noche("G", .6); p = pon(T, "pacu", "worried", x=0, y=3.0); AP_ = dict(SEN_D, **{"rarm.swing": 92.0, "rarm.raise": 8.0, "torso.pitch": 10.0}); p.k(0, QUIETO).k(6, AP_, "back"); quieto(p, 10, q(T, 50.35), AP_); CER = dict(OYE, **{"larm.raise": 118.0}); p.k(q(T, 50.35) + 5, CER, "io"); quieto(p, q(T, 50.35) + 9, T.n + 8, CER); p.caras = [(0, "worried")]; charla(p, 2, q(T, 50.4), "talk", "worried", 4); luz(T, 1.5, 9, 6, 70); T.c(0, (.3, 14.6, 4.0), (0, 2, 3.9), 42, 0).c(T.n - 1, (0, 12.0, 4.0), (0, 2, 4.0), 42, 0, "io")
T = noche("H", .6); asoma(T, 3, 20); p = pon(T, "pacu", "worried", x=0, y=3.0); p.k(0, CER).k(8, TIE, "io"); tiembla_p(p, 9, T.n + 2, a=1.2); p.caras = [(0, "worried")]; charla(p, 1, 9, "talk", "worried", 3); p.caras.append((17, "terror")); luz(T, 2, 8, 9, 130); T.c(0, (0, 12.0, 4.0), (0, 2, 4.0), 42, 0).c(20, (.2, 20.5, 2.6), (0, 0, 5.6), 42, 0, "io").c(T.n - 1, (.1, 18.4, 2.4), (0, 0, 6.0), 42, 0, "lin"); T.tiembla = [(14, 14, .1)]
if __name__ == "__main__": guarda(SALIDA, "silbon"); json.dump(POS, open(SALIDA + "/poses.json", "w"))
