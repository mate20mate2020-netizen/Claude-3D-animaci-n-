"""costa_plaza: plaza de adoquines con casas viejas, escalera y el cerro del pueblo atrás."""
import costa_kit as C
import sets as S
import modo_real as R


def build(rng, lk):
    k = C.Costa(); C.suelo("cobblestone_floor_04", 9.0, "#a58a70", -90, -40, 90, 90, 0, 1.0, .45, .72); t = [C.toldo_mat(c) for c in ("#d9a13a", "#3f7d5a")]
    k.casa(13.6, -21, 0, 15, 10, 20.2, "#dccaa6", cerca=True, toldo=t[0], puerta=0, balcon=((1, 1),)); k.casa(-15.2, -21, 0, 15, 10, 14.0, "#c79a80", cerca=True, toldo=t[1], puerta=2, balcon=((1, 1),))
    k.casa(29, -19, 0, 14, 10, 14.2, "#d6bfae", cerca=True, puerta=1); k.casa(-30.5, -20, 0, 14, 10, 20.0, "#cbb27e", cerca=True, puerta=1)
    for i in range(12):                                                                                                                       # escalera
        k.B.box((-.8, -17 - i * 1.5 - 6, i * .72 - 5.4), (14.4, 12, 12), k.piedra); k.B.box((-.8, -17 - i * 1.5 - .75, i * .72 + .66), (14.4, 1.75, .16), k.borde)
    k.B.box((-.8, -45, 2.2), (80, 20, 13), k.piedra)
    for x, y in ((34, 10), (36, 28)): k.casa(x, y, 0, 9, 13, 14, yaw=90)                                                                                     # sombras largas sobre la plaza
    k.cerro(50, 8.6); k.fin(); r = R.real; r("tree_small_02", 19.5, 22, 0, 40, 1.05)      # sombra de hojas adelante, en el piso: no mancha a los personajes
    r("street_lamp_01", 5.6, -13.4, 0, 90, 1.0); r("street_lamp_01", -7.8, -13.4, 0, 90, 1.0)
    for x, y, z, n, s in ((9.6, -13.6, 0, "wine_barrel_01", 1.1), (11.6, -13.9, 0, "wine_barrel_01", 1.1), (-9.8, -13.7, 0, "wooden_crate_01", 1.2), (-10.6, -13.9, 0, "wooden_crate_02", 1.2)): r(n, x, y, z, x * 40, s)
    for x in (4.3, 6.8, -9.0, -6.3): r("planter_pot_clay", x, -14.6, 0, x * 50, 2.0); r("shrub_04_0", x, -14.6, 1.6, x * 70, 1.6); r("shrub_03_1", x + .2, -14.5, 1.6, x * 30, 1.7)
    if lk.get("night"):
        for x in (5.6, -7.8): S.point((x, -11.6, 8.4), "#ffb469", 1000.0, .5)
        S.point((13, 6, 11), "#ffbe7a", 2600.0, 1.5); S.point((-13, 8, 11), "#ffbe7a", 2200.0, 1.5)      # faroles fuera de cuadro
