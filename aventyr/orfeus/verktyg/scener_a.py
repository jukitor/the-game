"""Scener: lägenheten i Pimlico."""
import math
from mathutils import Vector


def lagenhet(F):
    """Din lägenhet i Pimlico, en januarimorgon 1963. Gryning, snö ute, skrivbordslampan tänd."""
    B, D, H = 4.4, 5.0, 2.95
    tapet = F.mat_tapet((0.30, 0.31, 0.25), (0.25, 0.26, 0.2), 9, 0.35)
    r = F.rum(B, D, H, F.mat_golvplank((0.17, 0.09, 0.045), 0.12, 0.4), tapet, utan=("fram",))
    # fönster i bakväggen
    fx, fz, fb, fh = -0.4, 1.65, 1.15, 1.8
    F.hal(r["vagg_bak"], (fx, D, fz), (fb, 0.5, fh))
    fon = F.fonster("fonster", (fx, D + 0.02, fz), fb, fh, sprojs=(2, 3))
    F.yta(fon, "fonster")
    nisch = F.mat_puts((0.55, 0.53, 0.47), 0.3)
    F.lada("fonsternisch_u", (fb + 0.1, 0.25, 0.04), (fx, D - 0.08, fz - fh / 2 - 0.02), F.mat_lack((0.7, 0.68, 0.62), 0.4))
    # gardiner
    tyg = F.mat_tyg((0.28, 0.12, 0.08), 0.4)
    for s in (-1, 1):
        g = F.lada("gardin", (0.32, 0.06, 2.3), (fx + s * (fb / 2 + 0.2), D - 0.1, 1.6), tyg, avfasning=0.03)
        m = g.modifiers.new("veck", "WAVE"); m.use_x = True; m.use_y = False
        m.height = 0.03; m.width = 0.12; m.narrowness = 1.2
    F.cylinder("gardinstang", 0.012, fb + 1.0, (fx, D - 0.1, 2.78), F.mat_metall((0.6, 0.48, 0.28), 0.3), rot=(0, math.pi / 2, 0))

    # utsikt: husen mitt emot, snö på taken, dimma
    ute_tegel = F.mat_tegel((0.30, 0.22, 0.15), (0.5, 0.48, 0.45), 1.0, 0.5)
    F.lada("huset_mittemot", (30, 1, 14), (0, D + 12, 5), ute_tegel, avfasning=0)
    sno = F.mat_sno()
    F.lada("sno_tak", (30, 4, 0.3), (0, D + 13, 12.1), sno, avfasning=0.1)
    for i in range(7):
        for j in range(3):
            x = -9 + i * 3
            z = 1 + j * 3.2
            ljust = (i * 7 + j * 3) % 5 == 0
            F.lada("fonster_mittemot", (1.1, 0.1, 1.8), (x, D + 11.45, z),
                   F.mat_ljus((1, 0.75, 0.45), 2.0) if ljust else F.mat_enkel((0.02, 0.025, 0.03), 0.1), avfasning=0)
            F.lada("fonsterbleck_mittemot", (1.3, 0.25, 0.08), (x, D + 11.4, z - 0.95), sno, avfasning=0.02)
    F.lada("gatan_ute", (40, 20, 0.2), (0, D + 6, -3.5), sno, avfasning=0)
    F.lada("sno_fonsterbleck", (fb + 0.05, 0.22, 0.06), (fx, D + 0.2, fz - fh / 2 - 0.02), sno, avfasning=0.03)
    F.dimma((40, 20, 20), (0, D + 9, 5), 0.022, (0.75, 0.8, 0.9))
    # gryningsljus utifrån
    F.ljus_yta("himmel", (fx, D + 3, fz + 1.5), (fx, D - 2, 0.6), (3, 3), 700, (0.62, 0.72, 1.0))
    F.ljus_sol("dagsljus", (0.2, -1, -0.5), 0.6, (0.7, 0.78, 1.0), 8)
    F.varld((0.25, 0.3, 0.4), 0.15)

    # skrivbordet under fönstret
    bord = F.skrivbord("skrivbord", (fx, D - 0.5, 0), 1.45, 0.7)
    F.yta(bord, "skrivbord")
    bz = 0.76
    # skrivmaskin
    sm = F.grupp("skrivmaskin_g")
    svart = F.mat_lack((0.02, 0.022, 0.025), 0.3)
    delar = [F.lada("sm_kropp", (0.42, 0.34, 0.11), (0, 0, 0.055), svart, avfasning=0.03),
             F.lada("sm_topp", (0.38, 0.16, 0.08), (0, 0.06, 0.13), svart, avfasning=0.025),
             F.cylinder("sm_vals", 0.03, 0.5, (0, 0.11, 0.19), F.mat_enkel((0.03, 0.03, 0.03), 0.5), rot=(0, math.pi / 2, 0)),
             F.lada("sm_papper", (0.22, 0.004, 0.24), (0, 0.13, 0.29), F.mat_papper((0.85, 0.83, 0.76)), rot=(-0.25, 0, 0), avfasning=0)]
    knapp = F.mat_lack((0.8, 0.78, 0.7), 0.3)
    for rad in range(4):
        for k in range(10 - rad):
            delar.append(F.cylinder("sm_tangent", 0.011, 0.012, (-0.13 + k * 0.028 + rad * 0.014, -0.12 + rad * 0.035, 0.115 + rad * 0.012), knapp, sidor=12))
    F.koppla(delar, sm)
    sm.location = (fx + 0.05, D - 0.55, bz)
    sm.rotation_euler = (0, 0, 0.08)
    F.yta(sm, "skrivmaskin")
    # papper och askkopp
    F.lada("papper_hog", (0.21, 0.29, 0.02), (fx + 0.5, D - 0.6, bz + 0.01), F.mat_papper(), rot=(0, 0, -0.2), avfasning=0.002)
    F.cylinder("askkopp", 0.06, 0.025, (fx - 0.45, D - 0.7, bz + 0.012), F.mat_glas((0.7, 0.75, 0.7), 0.1), avfasning=0.008)
    # radio (kortvåg) på bordets vänstra del
    rg = F.grupp("radio_g")
    bakelit = F.mat_lack((0.14, 0.07, 0.035), 0.35)
    rd = [F.lada("radio_lada", (0.44, 0.24, 0.27), (0, 0, 0.135), F.mat_tra((0.22, 0.11, 0.05), 3, 0.3), avfasning=0.025),
          F.lada("radio_skala", (0.3, 0.01, 0.08), (0, -0.121, 0.19), F.mat_ljus((1, 0.8, 0.45), 1.5), avfasning=0.005),
          F.lada("radio_tyg", (0.3, 0.01, 0.1), (0, -0.121, 0.075), F.mat_tyg((0.35, 0.3, 0.2), 0.2, 400), avfasning=0.003)]
    for s in (-1, 1):
        rd.append(F.cylinder("radio_ratt", 0.022, 0.03, (s * 0.17, -0.13, 0.08), bakelit, rot=(math.pi / 2, 0, 0)))
    F.koppla(rd, rg)
    rg.location = (fx - 0.42, D - 0.4, bz)
    rg.rotation_euler = (0, 0, 0.12)
    F.yta(rg, "radio")
    F.ljus_punkt("radioglod", (fx - 0.42, D - 0.56, bz + 0.19), 0.6, (1, 0.7, 0.35), 0.05)
    # bordslampa
    lampa = F.lampa_bord("bordslampa", (fx + 0.55, D - 0.35, bz), energi=45, rot_z=-0.4)
    F.yta(lampa, "bordslampa")
    stol = F.stol("stol", (fx + 0.1, D - 1.15, 0), rot_z=math.pi + 0.3)

    # bokhylla längs vänster vägg
    hylla = F.bokhylla("bokhylla", (-B / 2 + 0.17, 2.6, 0), 1.6, 2.2, 0.3, 6, rot_z=math.pi / 2)
    F.yta(hylla, "bokhylla")
    # fåtölj framför bokhyllan
    fg = F.grupp("fatolj_g")
    plysch = F.mat_tyg((0.22, 0.17, 0.1), 0.6)
    fd = [F.lada("fatolj_sits", (0.75, 0.7, 0.22), (0, 0, 0.32), plysch, avfasning=0.08),
          F.lada("fatolj_rygg", (0.75, 0.2, 0.62), (0, 0.3, 0.68), plysch, rot=(-0.12, 0, 0), avfasning=0.08)]
    for s in (-1, 1):
        fd.append(F.lada("fatolj_arm", (0.16, 0.7, 0.32), (s * 0.38, 0.02, 0.52), plysch, avfasning=0.07))
    for sx in (-1, 1):
        for sy in (-1, 1):
            fd.append(F.cylinder("fatolj_ben", 0.025, 0.2, (sx * 0.32, sy * 0.28, 0.1), F.mat_tra((0.1, 0.05, 0.02), 2, 0.3), radie2=0.018))
    F.koppla(fd, fg)
    fg.location = (-1.2, 1.3, 0)
    fg.rotation_euler = (0, 0, -2.2)
    F.yta(fg, "fatolj")
    # mattan
    matta = F.lada("matta", (2.2, 1.6, 0.012), (-0.5, 2.3, 0.006), F.mat_tyg((0.25, 0.08, 0.06), 0.3, 80), avfasning=0.004)

    # höger vägg: kokvrå längst in, dörren mitt på, krok med rock närmast
    hx = B / 2
    # kokvrå: hylla med gasolkök och vattenkokare
    kok = F.grupp("kok")
    emalj = F.mat_lack((0.78, 0.76, 0.7), 0.3)
    kd = [F.lada("kok_bank", (0.6, 1.1, 0.9), (0, 0, 0.45), F.mat_tra((0.2, 0.12, 0.06), 2, 0.5), avfasning=0.01),
          F.lada("kok_skiva", (0.62, 1.12, 0.04), (0, 0, 0.92), F.mat_sten((0.3, 0.3, 0.3), 3, 0.5), avfasning=0.005),
          F.lada("gaskok", (0.45, 0.5, 0.1), (0, 0.2, 0.99), emalj, avfasning=0.015),
          F.cylinder("brannare", 0.06, 0.02, (0, 0.2, 1.05), F.mat_metall((0.1, 0.1, 0.1), 0.5))]
    F.koppla(kd, kok)
    kok.location = (hx - 0.32, 3.9, 0)
    vk = F.grupp("vattenkokare_g")
    krom = F.mat_metall((0.8, 0.8, 0.82), 0.12)
    vd = [F.klot("vk_kropp", 0.11, (0, 0, 0.1), krom, skala=(1, 1, 0.85)),
          F.cylinder("vk_pip", 0.015, 0.14, (-0.11, 0, 0.13), krom, rot=(0, -0.9, 0), radie2=0.008),
          F.cylinder("vk_lock", 0.035, 0.03, (0, 0, 0.2), F.mat_lack((0.02, 0.02, 0.02), 0.3))]
    hand = F.cylinder("vk_handtag", 0.012, 0.18, (0, 0, 0.24), F.mat_lack((0.02, 0.02, 0.02), 0.3), rot=(0, math.pi / 2, 0))
    vd.append(hand)
    F.koppla(vd, vk)
    vk.location = (hx - 0.32, 4.1, 1.05)
    vk.rotation_euler = (0, 0, 0.6)
    F.yta(vk, "vattenkokare")
    F.lada("hyllplan", (0.3, 1.0, 0.03), (hx - 0.15, 3.9, 1.8), F.mat_tra((0.2, 0.12, 0.06), 2, 0.5))
    for i in range(4):
        F.cylinder("burk", 0.05, 0.14, (hx - 0.15, 3.55 + i * 0.22, 1.885), F.mat_lack([(0.6, 0.1, 0.05), (0.2, 0.3, 0.15), (0.7, 0.6, 0.3), (0.15, 0.15, 0.4)][i], 0.4))

    # dörren
    dy = 2.5
    F.hal(r["vagg_h"], (hx, dy, 1.05), (0.4, 0.95, 2.1))
    dorr, blad = F.dorr("dorr", (hx - 0.03, dy, 0), 0.88, 2.05, rot_z=math.pi / 2, mat=F.mat_lack((0.18, 0.06, 0.04), 0.4),
                        karm=F.mat_lack((0.7, 0.68, 0.62), 0.45))
    F.yta(dorr, "utgang:ut")
    F.lada("trapphus", (0.1, 1.2, 2.3), (hx + 0.8, dy, 1.1), F.mat_puts((0.3, 0.28, 0.24)))
    # dörrmatta med vykort och tidning
    F.lada("dorrmatta", (0.5, 0.8, 0.02), (hx - 0.45, dy, 0.01), F.mat_tyg((0.25, 0.2, 0.12), 0.2, 60), avfasning=0.005)
    vk2 = F.lada("vykortet", (0.14, 0.09, 0.003), (hx - 0.62, dy - 0.2, 0.023), F.mat_papper((0.8, 0.76, 0.62)), rot=(0, 0, 0.5), avfasning=0)
    F.yta(vk2, "vykort")
    F.lager(vk2, "vykort")
    tid = F.grupp("tidningen")
    pap = F.mat_papper((0.72, 0.7, 0.64))
    td = [F.lada("tidning_a", (0.3, 0.42, 0.012), (0, 0, 0.007), pap, avfasning=0.002),
          F.lada("tidning_b", (0.29, 0.4, 0.006), (0.005, 0.005, 0.016), pap, rot=(0, 0, 0.04), avfasning=0.001)]
    rubrik = F.text("tidning_rubrik", "THE TIMES", (0, -0.14, 0.02), 0.035, F.mat_enkel((0.03, 0.03, 0.03), 0.8), rot=(0, 0, math.pi), djup=0.0005)
    td.append(rubrik)
    F.koppla(td, tid)
    tid.location = (hx - 0.42, dy + 0.12, 0.014)
    tid.rotation_euler = (0, 0, 1.9)
    F.yta(tid, "tidning")
    F.lager(tid, "tidning")
    # klädhängare med rock och hatt, mellan dörren och kokvrån
    kh = F.grupp("kladhangare")
    jarn = F.mat_lack((0.05, 0.04, 0.03), 0.4)
    kd2 = [F.cylinder("kh_stang", 0.02, 1.8, (0, 0, 0.9), F.mat_tra((0.15, 0.08, 0.04), 2, 0.4)),
           F.cylinder("kh_fot", 0.22, 0.03, (0, 0, 0.015), jarn, sidor=24)]
    for i in range(4):
        a_ = i * math.pi / 2
        kd2.append(F.cylinder("kh_krok", 0.01, 0.16, (0.07 * math.cos(a_), 0.07 * math.sin(a_), 1.72), jarn, rot=(0, 0.9, a_)))
    F.koppla(kd2, kh)
    kh.location = (hx - 0.55, 3.25, 0)
    F.yta(kh, "kladhangare")
    rock = F.grupp("rocken")
    ylle = F.mat_tyg((0.11, 0.105, 0.1), 0.2)
    rk = [F.cylinder("rock_kropp", 0.21, 1.1, (0, 0, -0.6), ylle, radie2=0.15, sidor=32),
          F.klot("rock_axel", 0.18, (0, 0, -0.06), ylle, skala=(1.0, 0.55, 0.35))]
    rk[0].scale = (1, 0.5, 1)
    sub = rk[0].modifiers.new("jämn", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    F.koppla(rk, rock)
    rock.location = (hx - 0.55, 3.08, 1.72)
    rock.rotation_euler = (0, 0, 0.3)
    F.yta(rock, "rock")
    F.lager(rock, "rock")
    hatt = F.grupp("hatten")
    hm = F.mat_tyg((0.06, 0.06, 0.06), 0.1)
    F.koppla([F.cylinder("hatt_b", 0.16, 0.012, (0, 0, 0), hm), F.cylinder("hatt_k", 0.09, 0.11, (0, 0, 0.06), hm, radie2=0.075)], hatt)
    hatt.location = (hx - 0.55, 3.25, 1.83)

    # taklampa (släckt) och lite damm i luften
    F.taklampa("taklampa", (0, 2.5, H), energi=0)
    F.dimma((B, D, H), (0, D / 2, H / 2), 0.012, (0.9, 0.9, 0.95), anisotropi=0.5)

    F.kamera((-0.75, 0.15, 1.58), (0.55, 4.6, 1.05), 20, skarpa=3.0, blandare=5.6)
    F.ljus_yta("fyll", (0.5, 0.3, 2.6), (-1, 3, 1), (1.5, 1.5), 25, (0.8, 0.85, 1.0))
    F.exponering(1.3)
    return {}


SCENER = {"lagenhet": lagenhet}
