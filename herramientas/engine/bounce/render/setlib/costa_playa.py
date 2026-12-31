"""costa_playa: orilla del mar con arena, muro de piedra, paseo y el pueblo en el cerro. Los personajes están parados en el agua baja."""
import bpy
import numpy as np

import costa_kit as C
import modo_real as R


def build(rng, lk):
    k = C.Costa(7); m = C.suelo("coast_sand_01", 10.0, "#b08e66", 0, 0, 1, 1, -50).data.materials[0]; nx, ny = 160, 120; X, Y = np.meshgrid(np.linspace(-80, 80, nx), np.linspace(-32, 60, ny))      # arena que baja hacia el agua
    Z = np.interp(-Y, (-60, -2, 8, 32), (-6, -.1, .75, 2.6)) + .10 * np.sin(X / 3.1 + Y / 5) * np.sin(Y / 2.3) + .05 * np.sin(X * 1.7) * np.sin(Y * 1.3 + X); i = np.arange(nx * ny).reshape(ny, nx)
    me = R._malla("arena", np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), np.zeros(nx * ny), [m]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); bpy.context.scene.collection.objects.link(bpy.data.objects.new("arena", me))
    C.agua(-300, -14, 300, 300, .42, -9.5)
    k.B.box((0, -34, 1.9), (200, 4, 9), k.piedra); k.B.box((0, -33.7, 6.6), (200, 4.8, .5), k.borde); k.B.box((0, -45, 1.8), (200, 20, 9), k.borde)
    for q in range(-60, 61): k.B.box((q * 1.1, -32, 8.3), (.1, .1, 3), k.hierro)
    for z in (8.1, 9.8): k.B.box((0, -32, z), (134, .13, .14), k.hierro)
    t = [C.toldo_mat(c) for c in ("#3f7d5a", "#d9a13a", "#b5493a")]; x = -58; j = 0
    while x < 58: w = rng.uniform(12, 15.5); k.casa(x + w / 2, -48, 6.3, w, 10, rng.choice((13.6, 14.2, 14.8)), C.COL[j % 8], cerca=True, toldo=t[j % 3] if j % 2 else None, puerta=1, balcon=((0, 1),)); x += w + .1; j += 1
    k.cerro(56, 7); k.fin(); r = R.real
    for x in (-21, -7, 9, 24): r("street_lamp_01", x, -33.4, 6.8, 90, .8)
    r("dead_tree_trunk_02", 5.5, -15, .9, 12, .8)
    for n, x, y, s in (("wine_barrel_01", -5.6, -24, 1.2), ("wine_barrel_01", -7.3, -24.6, 1.2), ("wooden_crate_01", -3.2, -23.3, 1.3), ("wooden_crate_02", -4.4, -22.2, 1.2), ("moon_rock_03", 13, -10, 5)): r(n, x, y, 1.7 if y < -20 else .2, x * 31, s)
