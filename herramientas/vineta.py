"""La viñeta del acto 3: junta la capa de Pacu y la de los espíritus (recortadas de arena_croma) sobre papel blanco, con tinta y acuarela celeste."""
import cv2
import numpy as np

W, H = 1080, 1920
_r = np.random.default_rng(4)
_g = lambda n, s: cv2.normalize(cv2.GaussianBlur(cv2.resize(_r.random((n, max(2, n * 9 // 16))).astype(np.float32), (W + 400, H + 400), interpolation=cv2.INTER_CUBIC), (0, 0), s), None, 0, 1, cv2.NORM_MINMAX)
NUBE1, NUBE2, PAPEL = _g(6, 60), _g(9, 40), _g(40, 6)
hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
sua = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def capa(ruta):
    """RGB (sin halo rosa) y máscara suave."""
    a = cv2.resize(cv2.cvtColor(cv2.imread(ruta), cv2.COLOR_BGR2RGB), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    k = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]                    # cuánto tiene de rosa chillón
    m = 1 - sua(k, 0.25, 0.75)
    dur = (m > 0.9).astype(np.uint8)
    dur = cv2.erode(dur, np.ones((3, 3)))
    lleno = a.copy()                                                    # los bordes toman el color de adentro
    for _ in range(3):
        b = cv2.blur(lleno * dur[..., None], (9, 9)); c = cv2.blur(dur.astype(np.float32), (9, 9))
        n = (c > 0.02) & (dur == 0); lleno[n] = b[n] / c[n][:, None]; dur[n] = 1
    return np.clip(lleno, 0, 1), cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3))), (0, 0), 1.2)


def tinta(rgb, m, borde=9, lo=40, hi=110):
    """Contorno grueso de la silueta + líneas finas de adentro."""
    duro = (m > 0.5).astype(np.uint8)
    e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (borde, borde))
    fuera = (cv2.dilate(duro, e) - cv2.erode(duro, np.ones((3, 3)))).astype(np.float32)
    g = cv2.bilateralFilter((rgb.max(2) * 255).astype(np.uint8), 7, 40, 7)
    c = cv2.Canny(g, lo, hi) * cv2.erode(duro, np.ones((5, 5)))
    c = cv2.dilate(c, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))).astype(np.float32) / 255
    return cv2.GaussianBlur(fuera, (0, 0), 1.0), cv2.GaussianBlur(c, (0, 0), 0.8)


def vineta(rp, rg, f, F=dict(entra=22, sosten=38, sube=70, prende=84, fin=104)):
    p, mp = capa(rp)
    g, mg = capa(rg)
    d = lambda n: n[(200 + int(60 * np.sin(f / 40))):, (200 - int(f)):][:H, :W]
    ap = sua(np.float32(f), F["entra"], F["entra"] + 22)                    # cuánto aparecieron los espíritus
    luz = sua(np.float32(f), F["prende"], F["fin"] - 4)
    # papel con acuarela celeste y rosa que sale del lado de los espíritus
    base = np.ones((H, W, 3), np.float32) * 0.995
    lado = sua(W * 0.80 - XX + 260 * (d(NUBE1) - 0.5), 0, W * 0.8)
    cel = lado * sua(d(NUBE1), 0.30, 0.75) * sua(YY, H * 0.22, H * 0.52) * ap
    ros = lado * sua(d(NUBE2), 0.35, 0.8) * sua(YY, H * 0.50, H * 0.85) * ap
    base = base * (1 - 0.62 * cel[..., None] * (1 - hexa("#6fd0ff"))) * (1 - 0.42 * ros[..., None] * (1 - hexa("#ff9adf")))
    # espíritus: la luz del dibujo pasa a celestes, abajo se deshacen en rosa
    lum = np.clip((g @ np.array([0.3, 0.59, 0.11], np.float32)) ** 0.75 * 1.05, 0, 1)[..., None]
    col = hexa("#2a6fe8") * (1 - lum) + hexa("#d9fbff") * lum
    col = np.where(lum < 0.35, hexa("#3a48c8") * (1 - lum / 0.35) + col * (lum / 0.35), col)
    baja = sua(YY + 130 * (d(NUBE2) - 0.5), H * 0.56, H * 0.74)[..., None]
    col = col * (1 - 0.7 * baja) + hexa("#f3b4ee") * 0.7 * baja
    fade = 1 - sua(YY + 200 * (d(NUBE2) - 0.5), H * 0.62, H * 0.80)
    izq = 0.55 + 0.45 * sua(XX, 0, W * 0.18)
    borde, lin = tinta(g, mg, 7, 55, 140)
    a = (mg * fade * izq * ap * 0.86)[..., None]
    halo = cv2.GaussianBlur(mg * fade * ap, (0, 0), 38)[..., None]
    out = base * (1 - 0.45 * halo * (1 - hexa("#8fe0ff")))
    out = out * (1 - a) + col * a
    li = (np.clip(borde * 0.75 + lin * 0.6, 0, 1) * fade * izq * ap)[..., None]
    out = out * (1 - li) + hexa("#4456c4") * li
    fondo_esp = out.copy()
    # Pacu: color de historieta, sombra azulada y contorno negro
    s = p.max(2, keepdims=True); rojo = (p[..., 0] - p[..., 2])[..., None] > 0.16
    luzp = sua(s, 0.70, 0.88)
    q = hexa("#a9c4ee") * (1 - luzp) + np.array([1, 1, 1], np.float32) * luzp
    q = q * sua(s, 0.30, 0.66) + hexa("#0b1024") * (1 - sua(s, 0.30, 0.66))      # los trazos de la cara, bien negros
    q = np.where(rojo, np.clip((p - 0.5) * 1.25 + 0.5, 0, 1), q)
    if luz > 0:                                                         # el aura se vuelve a prender
        h1, h2 = cv2.GaussianBlur(mp, (0, 0), 90)[..., None], cv2.GaussianBlur(cv2.dilate(mp, np.ones((41, 41))), (0, 0), 26)[..., None]
        out = out * (1 - luz * np.clip(1.5 * h1, 0, 1) * (1 - hexa("#35b6ff")))
        out = out * (1 - luz * 0.85 * h2) + hexa("#e9fdff") * luz * 0.85 * h2
    bp, lp = tinta(q, mp, 13, 50, 120)
    out = out * (1 - mp[..., None]) + q * mp[..., None]
    lt = np.clip(bp + lp * 0.95, 0, 1)[..., None]
    out = out * (1 - lt) + hexa("#0b1024") * lt
    # las manos se transparentan apenas sobre su espalda
    enc = (mg * mp * ap * 0.34)[..., None] * (1 - luz)
    out = out * (1 - enc) + fondo_esp * enc
    # onda suave cuando lo agarran
    k = f - F["sosten"]
    if 0 <= k < 16 and mp.max() > 0:
        ys, xs = np.nonzero((mp > 0.5) & (mg > 0.3)) if ((mp > 0.5) & (mg > 0.3)).any() else np.nonzero(mp > 0.5)
        r = np.hypot(XX - xs.mean(), YY - ys.mean()); an = np.exp(-((r - 60 - 52 * k) / (10 + 1.5 * k)) ** 2) * (1 - k / 16)
        out = out * (1 - 0.7 * an[..., None] * (1 - hexa("#4cc4ff")))
    out = out * (1 - 0.018 * d(PAPEL)[..., None])
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


if __name__ == "__main__":
    import sys
    c, sal = sys.argv[1:3]
    ims = [cv2.resize(vineta(f"{c}/18p/f/{f:04d}.png", f"{c}/18g/f/{f:04d}.png", f), (432, 768), interpolation=cv2.INTER_AREA) for f in map(int, sys.argv[3:])]
    cv2.imwrite(sal, cv2.cvtColor(np.hstack(ims), cv2.COLOR_RGB2BGR))
