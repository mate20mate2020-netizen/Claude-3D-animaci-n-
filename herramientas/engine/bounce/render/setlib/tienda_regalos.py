"""tienda_regalos: tienda de devoluciones. Estante grande atrás (tabla para pararse en z=3.2, x de -9 a 9, y=-10), mostrador a la
izquierda de la pantalla (x=19, y=-5) y puerta de vidrio a la derecha (x=-16). Cámara del lado +y; las paredes se ocultan solas."""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -24.0, 28.0, -13.0, 16.0, 14.0
    plane("tr_piso", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, mat("tr_piso", "#e9e2d3", 0.35))
    B = Batch("tr_baldosas")
    for i in range(18):
        for j in range(12):
            if (i + j) % 2: B.box((X0 + 1.5 + i * 3, Y0 + 1.5 + j * 3, 0.01), (3, 3, 0.02), mat("tr_bald", "#cfe3ee", 0.35))
    B.build()
    pared, zoc, blanco = mat("tr_pared", "#ffd9a0", 0.8), mat("tr_zoc", "#e4572e", 0.6), mat("trim", "#fff8ec", 0.5)
    def muro(n, c, t, p, nn, extra=None):
        W = Batch(n); W.box((c[0], c[1], H / 2), (t[0], t[1], H), pared); W.box((c[0], c[1], 0.7), (t[0] + 0.1, t[1] + 0.1, 1.4), zoc)
        if extra: extra(W)
        cutaway(W.build(), p, nn)
    def fondo(W):
        for i in range(26):
            W.box((X0 + 1 + i * 2, Y0 + 0.3, H - 0.9), (1.0, 0.5, 1.6), zoc if i % 2 else blanco)
        W.box((-16, Y0 + 0.3, 4.5), (7.4, 0.3, 9.0), blanco); W.box((-16, Y0 + 0.45, 4.4), (6.6, 0.2, 8.4), emit_mat("tr_vidrio", "#bfe6ff", 1.6))
        W.box((-16, Y0 + 0.6, 4.4), (0.35, 0.2, 8.4), blanco)
        for s in (-1, 1): W.box((-16 + s * 0.6, Y0 + 0.8, 4.2), (0.2, 0.3, 1.6), mat("tr_manija", "#d4a017", 0.3))
        W.box((19, Y0 + 0.5, 9.6), (13.0, 0.4, 2.2), zoc)
    muro("tr_fondo", (2, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), fondo)
    muro("tr_frente", (2, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    muro("tr_izq", (X0 - 0.25, 1.5), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0)); muro("tr_der", (X1 + 0.25, 1.5), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0))
    K.text("DEVOLUCIONES", (19, Y0 + 0.75, 9.6), 1.45, "#ffffff", emit=1.0)
    E = Batch("tr_estante"); mad, osc = mat("tr_madera", "#b9773f", 0.6), mat("tr_madera2", "#8a5228", 0.7)
    E.box((0, -12.3, 6.4), (19.4, 0.3, 12.4), mat("tr_fondoest", "#2f8f9d", 0.7))
    for x in (-9.6, 9.6): E.box((x, -10.4, 6.4), (0.5, 4.2, 12.6), mad)
    for z in (0.3, 3.05, 10.3, 12.7): E.box((0, -10.4, z), (19.4, 4.2, 0.35), mad)
    E.box((0, -8.25, 3.05), (19.4, 0.15, 0.55), zoc)
    cols = ("#ef4444", "#3b82f6", "#22c55e", "#facc15", "#a855f7", "#fb7185", "#14b8a6")
    def cajita(x, y, z, t, i):
        E.box((x, y, z + t / 2), (t, t, t), mat("tr_c%d" % (i % 7), cols[i % 7], 0.5)); E.box((x, y, z + t / 2), (t * 0.2, t * 1.03, t * 1.02), blanco); E.box((x, y, z + t / 2), (t * 1.03, t * 0.2, t * 1.02), blanco)
    for i in range(9): cajita(-8.0 + i * 2.0, -10.2, 0.48, 1.2 + 0.5 * ((i * 7) % 3) / 2, i); cajita(-8.1 + i * 2.02, -10.4, 10.48, 1.0 + 0.6 * ((i * 5) % 3) / 2, i + 3)
    E.build()
    M = Batch("tr_mostrador"); M.box((19, -5.0, 1.6), (11.0, 3.0, 3.2), mat("tr_most", "#2f6f8f", 0.6)); M.box((19, -5.0, 3.3), (11.6, 3.6, 0.3), blanco)
    M.box((23.2, -5.2, 4.1), (1.9, 1.6, 1.3), mat("tr_caja", "#3b3f4a", 0.4)); M.box((23.2, -4.8, 5.2), (1.5, 0.3, 1.0), emit_mat("tr_pant", "#7dffb0", 1.2))
    for i in range(3): M.box((15.0 + i * 0.25, -11.0, 1.0 + i * 1.9), (2.4 - i * 0.3, 2.0, 1.9), mat("tr_carton", "#c08a4e", 0.8))
    M.build()
    C = Batch("tr_techo"); C.box((2, 1, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("ceiling", "#f6ead6", 0.8)); cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, 1.0, H - 1.0), (18.0, 9.0), 1500.0, "#fff2dc", shadow=True, square=True)
    K.area_light((19, 1.0, H - 1.0), (9.0, 9.0), 800.0, "#fff2dc", shadow=False, square=True)
