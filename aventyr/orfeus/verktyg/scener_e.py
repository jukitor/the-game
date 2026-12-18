"""Scener: Heathrow om natten (flygplats) och skyddshuset i Kreuzberg (skyddshuset)."""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector, Matrix

TEX = Path(__file__).resolve().parent / "texturer"
TYPSNITT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


# ---------------------------------------------------------------------------
#  Hjälpfunktioner
# ---------------------------------------------------------------------------
def _mesh(F, namn, verts, faces, mat=None, jamn=False):
    me = bpy.data.meshes.new(namn)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    o = bpy.data.objects.new(namn, me)
    bpy.context.scene.collection.objects.link(o)
    if jamn:
        for p in me.polygons:
            p.use_smooth = True
    if mat:
        me.materials.append(mat)
    return o


def _rotkropp(F, namn, profil, mat=None, sidor=48, sy=1.0):
    """Rotationskropp längs X. profil = [(x, radie, z-mitt), ...] från ena änden till den andra."""
    verts, faces = [], []
    for (x, r, zc) in profil:
        for i in range(sidor):
            a = 2 * math.pi * i / sidor
            verts.append((x, r * math.cos(a) * sy, zc + r * math.sin(a)))
    n = len(profil)
    for j in range(n - 1):
        for i in range(sidor):
            a, b = j * sidor + i, j * sidor + (i + 1) % sidor
            faces.append((a, b, b + sidor, a + sidor))
    faces.append(tuple(range(sidor))[::-1])
    faces.append(tuple(range((n - 1) * sidor, n * sidor)))
    return _mesh(F, namn, verts, faces, mat, jamn=True)


def _vinge(F, namn, rot, topp, tjock_rot, tjock_topp, mat, avfasning=0.06):
    """Avsmalnande vinge/fena. rot och topp = (främre kant, bakre kant) som 3D-punkter."""
    (r0, r1), (t0, t1) = rot, topp
    r0, r1, t0, t1 = map(Vector, (r0, r1, t0, t1))
    # tjockleken vinkelrätt mot vingplanet
    n = (r1 - r0).cross(t0 - r0).normalized()
    v = [r0 + n * tjock_rot / 2, r1 + n * tjock_rot * 0.15, t1 + n * tjock_topp * 0.15, t0 + n * tjock_topp / 2,
         r0 - n * tjock_rot / 2, r1 - n * tjock_rot * 0.15, t1 - n * tjock_topp * 0.15, t0 - n * tjock_topp / 2]
    f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    o = _mesh(F, namn, v, f, mat)
    F._avfasa(o, avfasning, 3)
    return o


def _ljus_osynliga():
    """Ljuskällorna själva syns inte för kameran (ytljus skulle annars synas som vita rektanglar)."""
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.visible_camera = False


def _flygplanslack(F):
    """Flygkroppens lack: vit ovansida, röd rand, silvergrå undersida (efter objektets Z)."""
    m, nt, p = F._mat("bea_lack")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.75
    mr.inputs["From Max"].default_value = 1.75
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "CONSTANT"
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.42, 0.43, 0.45, 1)       # silver undersida
    e[1].position, e[1].color = 0.465, (0.36, 0.035, 0.03, 1)     # röd rand
    e3 = e.new(0.53); e3.color = (0.74, 0.74, 0.72, 1)            # vit
    nt.links.new(mr.outputs["Result"], r.inputs["Fac"])
    # smuts och avgasstrimmor
    n = F._brus(nt, F._koord(nt, 0.4), 3, 6)
    sm = F._ramp(nt, n.outputs["Fac"], [(0.35, (0.8, 0.8, 0.8)), (0.7, (1, 1, 1))])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1
    nt.links.new(r.outputs["Color"], mul.inputs[6]); nt.links.new(sm.outputs["Color"], mul.inputs[7])
    # cockpitrutor: mörkt glas i ett band runt nosen, med ramar
    def _m(op, a, b=0.0):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    x, z, y = sep.outputs["X"], sep.outputs["Z"], sep.outputs["Y"]
    zt = _m("ADD", z, _m("MULTIPLY", _m("SUBTRACT", x, 15.6), 0.32))
    mask = _m("MULTIPLY", _m("GREATER_THAN", x, 15.55), _m("LESS_THAN", x, 17.25))
    mask = _m("MULTIPLY", mask, _m("GREATER_THAN", zt, 0.62))
    mask = _m("MULTIPLY", mask, _m("LESS_THAN", zt, 1.02))
    ram = _m("LESS_THAN", _m("FRACT", _m("DIVIDE", _m("ADD", x, _m("MULTIPLY", _m("ABSOLUTE", y, 0), 0.6)), 0.5)), 0.12)
    mask = _m("MULTIPLY", mask, _m("SUBTRACT", 1.0, ram))
    glas = nt.nodes.new("ShaderNodeMix"); glas.data_type = "RGBA"
    nt.links.new(mask, glas.inputs["Factor"])
    nt.links.new(mul.outputs[2], glas.inputs[6]); glas.inputs[7].default_value = (0.01, 0.012, 0.015, 1)
    nt.links.new(glas.outputs[2], p.inputs["Base Color"])
    # undersidan är metallisk
    met = nt.nodes.new("ShaderNodeMath"); met.operation = "LESS_THAN"; met.inputs[1].default_value = 0.46
    nt.links.new(mr.outputs["Result"], met.inputs[0])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.8
    nt.links.new(met.outputs[0], mm.inputs[0])
    nt.links.new(mm.outputs[0], p.inputs["Metallic"])
    p.inputs["Roughness"].default_value = 0.22
    F._in(p, "Coat Weight", "Clearcoat").default_value = 0.5
    return m


def _rundad(F, namn, storlek, plats, mat, avfasning, niva=2):
    o = F.lada(namn, storlek, plats, mat, avfasning=avfasning)
    sub = o.modifiers.new("jämn", "SUBSURF"); sub.levels = 1; sub.render_levels = niva
    F._jamn(o)
    return o


def taxi(F, namn, plats, rot_z=0.0, lyktor=False):
    """Svart London-taxi (Austin FX4-liknande: rundad, högt tak) med gul TAXI-skylt. Fronten mot +X innan rot_z."""
    lack = F.mat_lack((0.012, 0.012, 0.014), 0.15)
    krom = F.mat_metall((0.85, 0.85, 0.85), 0.12)
    gummi = F.mat_enkel((0.02, 0.02, 0.02), 0.8)
    rut = F.mat_glas((0.3, 0.33, 0.36), 0.05)
    L, B = 4.55, 1.74
    d = [_rundad(F, namn + "_kaross", (L, B, 0.72), (0, 0, 0.66), lack, 0.2),
         _rundad(F, namn + "_skarmar_f", (1.25, B + 0.06, 0.55), (L / 2 - 0.62, 0, 0.62), lack, 0.22),
         _rundad(F, namn + "_skarmar_b", (1.1, B + 0.06, 0.55), (-L / 2 + 0.6, 0, 0.62), lack, 0.22),
         _rundad(F, namn + "_hytt", (2.55, B - 0.12, 0.8), (-0.35, 0, 1.3), lack, 0.2),
         _rundad(F, namn + "_rutor", (2.38, B - 0.08, 0.5), (-0.33, 0, 1.38), rut, 0.12),
         _rundad(F, namn + "_motorhuv", (1.25, B - 0.3, 0.3), (L / 2 - 0.75, 0, 0.92), lack, 0.12)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = sx * (L / 2 - 0.72)
            d.append(F.cylinder(namn + "_hjul", 0.34, 0.2, (x, sy * (B / 2 - 0.03), 0.34), gummi, rot=(math.pi / 2, 0, 0)))
            d.append(F.cylinder(namn + "_nav", 0.15, 0.21, (x, sy * (B / 2 - 0.02), 0.34), krom, rot=(math.pi / 2, 0, 0)))
    d.append(F.lada(namn + "_grill", (0.06, 0.6, 0.38), (L / 2 + 0.02, 0, 0.72), krom, avfasning=0.03))
    for sx in (-1, 1):
        d.append(F.lada(namn + "_stotfangare", (0.1, B + 0.02, 0.1), (sx * (L / 2 + 0.06), 0, 0.38), krom, avfasning=0.04))
    for sy in (-1, 1):
        d.append(F.cylinder(namn + "_lykta", 0.1, 0.06, (L / 2 - 0.05, sy * 0.62, 0.85),
                            F.mat_ljus((1, 0.88, 0.65), 25) if lyktor else krom, rot=(0, math.pi / 2, 0)))
        d.append(F.lada(namn + "_baklykta", (0.04, 0.1, 0.12), (-L / 2 - 0.01, sy * 0.68, 0.78),
                        F.mat_ljus((1, 0.05, 0.02), 6) if lyktor else F.mat_lack((0.4, 0.02, 0.02), 0.2)))
        if lyktor:
            d.append(F.ljus_spot(namn + "_strålkastare", (L / 2 + 0.1, sy * 0.62, 0.85), (L / 2 + 10, sy * 0.9, 0.0), 600,
                                 (1, 0.88, 0.65), 50, 0.6))
    d.append(F.lada(namn + "_list", (L * 0.9, B + 0.03, 0.03), (0, 0, 0.9), krom, avfasning=0.01))
    gul = F.mat_ljus((1.0, 0.55, 0.04), 3.0)
    svart = F.mat_enkel((0.01, 0.01, 0.01), 0.5)
    sk = [F.lada(namn + "_skyltlada", (0.2, 0.46, 0.15), (0.4, 0, 1.78), gul, avfasning=0.02)]
    for s in (-1, 1):
        sk.append(F.text(namn + "_skylttext", "TAXI", (0.4 + s * 0.102, 0, 1.775), 0.1, svart,
                         rot=(math.pi / 2, 0, s * math.pi / 2), djup=0.002, typsnitt=TYPSNITT))
    d += sk
    d.append(F.ljus_punkt(namn + "_skyltljus", (0.4, 0, 1.95), 4, (1, 0.6, 0.15), 0.08))
    G = F.grupp(namn)
    F.koppla(d, G)
    G.location = plats
    G.rotation_euler = (0, 0, rot_z)
    return G


# ---------------------------------------------------------------------------
#  Flygplanet (fyrmotorigt turbopropplan, tidigt 60-tal)
# ---------------------------------------------------------------------------
ZC = 3.4     # flygkroppens axel över marken
R = 1.75     # flygkroppens radie


def flygplan(F, plats, rot_z):
    """Lokala axlar: X framåt (nosen), Y babord (vänster), Z upp. Returnerar (gruppen, dörrens lokala x)."""
    lack = _flygplanslack(F)
    vit = F.mat_lack((0.72, 0.72, 0.7), 0.25)
    rod = F.mat_lack((0.36, 0.035, 0.03), 0.3)
    silver = F.mat_metall((0.6, 0.61, 0.63), 0.3)
    morkt = F.mat_metall((0.12, 0.12, 0.13), 0.4)
    gummi = F.mat_enkel((0.02, 0.02, 0.02), 0.85)
    d = []
    prof = [(18.6, 0.05, -0.35), (18.45, 0.45, -0.3), (18.0, 0.9, -0.22), (17.2, 1.3, -0.12), (16.0, 1.6, -0.04),
            (14.5, 1.74, 0), (13.0, R, 0), (-8.0, R, 0), (-10.5, 1.68, 0.06), (-13.0, 1.45, 0.2), (-15.5, 1.05, 0.45),
            (-17.6, 0.62, 0.72), (-19.2, 0.22, 0.95), (-19.5, 0.05, 1.0)]
    kropp = _rotkropp(F, "flygkropp", prof, lack, 64)
    kropp.location = (0, 0, ZC)
    d.append(kropp)
    # främre dörren (babord): hål och ett varmt upplyst inre
    dx = 13.3
    hal = F.lada("dorrhal", (0.86, 1.2, 1.72), (dx, 1.6, ZC + 0.02), avfasning=0)
    F.subtrahera(kropp, hal)
    d.append(F.lada("dorr_inre_bak", (2.4, 0.05, 2.0), (dx, 0.9, ZC + 0.1), F.mat_ljus((1, 0.72, 0.45), 1.2), avfasning=0))
    d.append(F.lada("dorr_inre_golv", (2.4, 1.0, 0.05), (dx, 1.3, ZC - 0.86), F.mat_tyg((0.25, 0.08, 0.06), 0.2), avfasning=0))
    d.append(F.lada("dorr_inre_tak", (2.4, 1.2, 0.05), (dx, 1.3, ZC + 0.88), F.mat_ljus((1, 0.8, 0.55), 6.0), avfasning=0))
    d.append(F.ljus_punkt("dorrljus", (dx, 1.25, ZC + 0.5), 160, (1, 0.75, 0.45), 0.2))
    # dörrbladet uppfällt framåt längs kroppen
    d.append(F.lada("dorrblad", (0.88, 0.07, 1.72), (dx + 0.95, 1.86, ZC + 0.02), vit, rot=(0, 0, 0.08), avfasning=0.03))
    d.append(F.lada("dorrkarm", (1.0, 0.04, 1.84), (dx, 1.73, ZC + 0.02), silver, avfasning=0.01))
    # runda/ovala fönster som lyser varmt (båda sidor)
    fonsterljus = F.mat_ljus((1.0, 0.78, 0.5), 8.0)
    ram = F.mat_metall((0.5, 0.5, 0.52), 0.25)
    zf = 0.32
    yf = math.sqrt(R * R - zf * zf)
    for s in (1, -1):
        x = 11.4
        while x > -9.5:
            if not (s == 1 and abs(x - dx) < 0.9):
                d.append(F.klot("fonster", 0.21, (x, s * (yf - 0.02), ZC + zf), fonsterljus, skala=(1.05, 0.22, 1.25)))
                d.append(F.klot("fonsterram", 0.24, (x, s * (yf - 0.035), ZC + zf), ram, skala=(1.05, 0.2, 1.22)))
            x -= 1.38
    # text och logga
    tz = 0.93
    ty = math.sqrt(R * R - tz * tz) + 0.012
    vinkel = math.atan2(tz, ty)
    morkblatt = F.mat_enkel((0.02, 0.025, 0.05), 0.4)
    t = F.text("bea_text", "BRITISH EUROPEAN AIRWAYS", (5.2, ty + 0.035, ZC + tz), 0.72, morkblatt,
               rot=(math.pi / 2 - vinkel, 0, math.pi), djup=0.004, typsnitt=TYPSNITT)
    d.append(t)
    d.append(F.text("reg_text", "G-APEB", (-11.0, 1.615, ZC + 0.4), 0.3, morkblatt,
                    rot=(math.pi / 2, 0, math.pi + 0.0), djup=0.004, typsnitt=TYPSNITT))
    # vingarna (lågvinge med lite V-form)
    zv = -1.2
    for s in (1, -1):
        d.append(_vinge(F, "vinge", ((2.2, s * 1.2, ZC + zv), (-3.6, s * 1.2, ZC + zv)),
                        ((-0.1, s * 18.2, ZC + zv + 1.05), (-2.2, s * 18.2, ZC + zv + 1.05)), 0.7, 0.2, vit, 0.08))
        # klaffskena / vingrot
        d.append(F.lada("vingrot", (6.0, 0.6, 0.6), (-0.6, s * 1.3, ZC + zv + 0.05), silver, avfasning=0.2))
        # motorgondoler
        for yy in (4.7, 9.6):
            frac = yy / 18.2
            zv_y = ZC + zv + 1.05 * frac
            le = 2.2 + (-0.1 - 2.2) * frac
            zn = zv_y + 0.42
            gprof = [(le + 3.1, 0.05, 0), (le + 2.95, 0.42, -0.02), (le + 2.4, 0.58, -0.05), (le + 0.5, 0.62, -0.08),
                     (le - 2.0, 0.55, -0.02), (le - 4.3, 0.2, 0.08), (le - 4.6, 0.05, 0.1)]
            g = _rotkropp(F, "motorgondol", gprof, vit, 32, sy=0.9)
            g.location = (0, s * yy, zn)
            d.append(g)
            # luftintag under
            d.append(F.lada("luftintag", (1.2, 0.5, 0.3), (le + 1.9, s * yy, zn - 0.55), morkt, avfasning=0.1))
            # avgasrör, sotigt
            d.append(F.cylinder("avgasror", 0.13, 0.9, (le - 1.0, s * (yy + 0.55), zn + 0.05), F.mat_metall((0.15, 0.13, 0.12), 0.6, 0.3),
                                rot=(0, math.pi / 2, 0)))
            # spinner och propeller (fyra blad)
            sx = le + 3.2
            d.append(_rotkropp(F, "spinner", [(sx + 0.75, 0.02, 0), (sx + 0.6, 0.18, 0), (sx + 0.3, 0.32, 0), (sx, 0.36, 0),
                                               (sx - 0.05, 0.3, 0)], silver, 24))
            d[-1].location = (0, s * yy, zn)
            vrid = (0.25 if yy < 6 else 0.6) * s
            for k in range(4):
                a = vrid + k * math.pi / 2
                M = Matrix.Rotation(a, 4, "X") @ Matrix.Rotation(0.35, 4, "Z")
                c = M @ Vector((0, 0, 1.18))
                bl = F.lada("propellerblad", (0.07, 0.3, 1.95), (sx + 0.15, s * yy + c.y, zn + c.z), morkt, avfasning=0.03)
                bl.rotation_euler = M.to_euler()
                d.append(bl)
                d.append(F.lada("propellerspets", (0.075, 0.305, 0.22), (sx + 0.15, s * yy + (M @ Vector((0, 0, 2.08))).y,
                                                                         zn + (M @ Vector((0, 0, 2.08))).z),
                                F.mat_lack((0.7, 0.6, 0.05), 0.4), rot=M.to_euler(), avfasning=0.02))
        # huvudställ under inre motorn
        yy = 4.7
        x0 = -0.8
        d.append(F.cylinder("stalben", 0.12, ZC + zv - 0.6, (x0, s * yy, (ZC + zv - 0.6) / 2 + 0.55), silver))
        d.append(F.lada("stalarm", (0.7, 0.3, 0.2), (x0, s * yy, 0.75), silver, avfasning=0.04))
        for dy in (-0.32, 0.32):
            d.append(F.cylinder("hjul", 0.55, 0.3, (x0, s * yy + dy, 0.55), gummi, rot=(math.pi / 2, 0, 0)))
        d.append(F.lada("stallucka", (2.5, 0.05, 1.0), (x0, s * (yy - 0.75), ZC + zv - 0.3), vit, avfasning=0.02))
    # noshjul
    d.append(F.cylinder("nosben", 0.08, 1.4, (14.6, 0, 1.15), silver))
    for dy in (-0.2, 0.2):
        d.append(F.cylinder("noshjul", 0.38, 0.22, (14.6, dy, 0.38), gummi, rot=(math.pi / 2, 0, 0)))
    # stjärtfena och stabilisatorer
    d.append(_vinge(F, "stjartfena", ((-11.0, 0, ZC + 1.2), (-18.4, 0, ZC + 1.2)),
                    ((-16.6, 0, ZC + 7.2), (-19.2, 0, ZC + 7.2)), 0.5, 0.18, rod, 0.1))
    d.append(F.lada("fenrot", (6.0, 0.5, 0.6), (-14.0, 0, ZC + 1.25), rod, avfasning=0.2))
    for s in (1, -1):
        d.append(_vinge(F, "stabilisator", ((-15.2, s * 0.3, ZC + 1.0), (-18.6, s * 0.3, ZC + 1.0)),
                        ((-17.4, s * 6.6, ZC + 1.9), (-19.0, s * 6.6, ZC + 1.9)), 0.35, 0.12, vit, 0.05))
    # BEA på fenan (vit text på röd fena), båda sidor
    for s in (1, -1):
        d.append(F.text("fen_bea", "BEA", (-16.2, s * 0.2, ZC + 4.2), 0.95, F.mat_lack((0.8, 0.8, 0.78), 0.3),
                        rot=(math.pi / 2, 0, math.pi if s > 0 else 0), djup=0.005, typsnitt=TYPSNITT))
    # antisolljus: röd blinkande lampa på ryggen och navigationsljus på vingspetsarna
    d.append(F.klot("antikollision", 0.12, (2.0, 0, ZC + R + 0.05), F.mat_ljus((1, 0.05, 0.02), 40)))
    d.append(F.ljus_punkt("antikollision_ljus", (2.0, 0, ZC + R + 0.3), 15, (1, 0.06, 0.03), 0.1))
    d.append(F.klot("navljus_b", 0.1, (-1.2, 18.25, ZC + zv + 1.05), F.mat_ljus((1, 0.05, 0.02), 30)))
    d.append(F.klot("navljus_s", 0.1, (-1.2, -18.25, ZC + zv + 1.05), F.mat_ljus((0.1, 1, 0.2), 30)))
    G = F.grupp("flygplanet")
    F.koppla(d, G)
    G.location = plats
    G.rotation_euler = (0, 0, rot_z)
    return G, dx


def flygtrappa(F, plats, rot_z, dx):
    """Rullande trappa vid främre dörren (byggs i flygplanets lokala koordinater, ut mot +Y)."""
    vit = F.mat_lack((0.62, 0.62, 0.6), 0.4)
    gra = F.mat_metall((0.35, 0.36, 0.37), 0.45)
    steg_m = F.mat_metall((0.3, 0.3, 0.3), 0.6, rost=0.2)
    sno = F.mat_sno()
    gummi = F.mat_enkel((0.02, 0.02, 0.02), 0.85)
    d = []
    topp = ZC - 0.86          # dörrtröskeln
    y0 = 1.95                 # plattformens inre kant
    yp = 3.0                  # plattformens yttre kant / översta steget
    w = 1.3
    n = 13
    sh = topp / n
    sd = 0.27
    # plattform med räcke
    d.append(F.lada("trappa_plattform", (w + 0.2, yp - y0, 0.1), (dx, (y0 + yp) / 2, topp - 0.05), steg_m, avfasning=0.01))
    for i in range(n):
        z = topp - (i + 1) * sh
        y = yp + i * sd + sd / 2
        d.append(F.lada("trappa_steg", (w, sd + 0.02, 0.05), (dx, y, z), steg_m, avfasning=0.008))
        if i % 3 == 1:
            d.append(F.lada("trappa_sno", (w * 0.7, sd * 0.6, 0.025), (dx + 0.1, y + 0.03, z + 0.035), sno, avfasning=0.01))
    yb = yp + n * sd
    langd = math.hypot(yb - yp, topp)
    lut = math.atan2(topp, yb - yp)
    for s in (-1, 1):
        x = dx + s * (w / 2 + 0.05)
        # vangstycken (sidobalkar) med panel
        d.append(F.lada("trappa_vange", (0.08, langd + 0.2, 0.35), (x, (yp + yb) / 2, topp / 2 - 0.05), vit, rot=(lut, 0, 0), avfasning=0.01))
        # ledstänger
        hz = 0.95
        d.append(F.cylinder("trappa_ledstang", 0.025, langd + 0.1, (x, (yp + yb) / 2, topp / 2 + hz), gra,
                            rot=(-(math.pi / 2 - lut), 0, 0)))
        d.append(F.cylinder("trappa_ledstang_p", 0.025, yp - y0 + 0.1, (x, (y0 + yp) / 2 + 0.05, topp + hz), gra, rot=(math.pi / 2, 0, 0)))
        for j in range(0, n + 1, 3):
            y = yp + j * sd
            z = topp - j * sh
            d.append(F.cylinder("trappa_stolpe", 0.02, hz, (x, y, z + hz / 2), gra))
        d.append(F.cylinder("trappa_stolpe", 0.02, hz, (x, y0 + 0.1, topp + hz / 2), gra))
        # lampor på räcket (glober)
        for j in (0, 6, 12):
            y = yp + j * sd
            z = topp - j * sh + hz + 0.08
            d.append(F.klot("trappa_lampa", 0.055, (x, y, z), F.mat_ljus((1, 0.82, 0.55), 12)))
            d.append(F.ljus_punkt("trappa_lampljus", (x, y, z + 0.02), 6, (1, 0.8, 0.5), 0.05))
        # chassi och hjul
        d.append(F.lada("trappa_chassi", (0.12, yb - y0 + 0.4, 0.18), (x, (y0 + yb) / 2, 0.42), gra, avfasning=0.01))
        for y in (y0 + 0.4, yb - 0.1):
            d.append(F.cylinder("trappa_hjul", 0.24, 0.15, (x + s * 0.08, y, 0.24), gummi, rot=(0, math.pi / 2, 0)))
    # stödben och tvärbalkar under plattformen
    for s in (-1, 1):
        for y in (y0 + 0.15, yp - 0.1):
            d.append(F.lada("trappa_stod", (0.09, 0.09, topp - 0.5), (dx + s * (w / 2 - 0.05), y, (topp - 0.5) / 2 + 0.45), gra))
    d.append(F.lada("trappa_tvar", (w, 0.12, 0.12), (dx, yp + 0.4, 0.45), gra))
    # skylt på sidan
    d.append(F.lada("trappa_skylt", (0.02, 1.2, 0.26), (dx + w / 2 + 0.1, yp + 1.6, topp / 2 + 0.25), F.mat_lack((0.36, 0.035, 0.03), 0.3),
                    rot=(lut, 0, 0), avfasning=0.005))
    G = F.grupp("trappan")
    F.koppla(d, G)
    G.location = plats
    G.rotation_euler = (0, 0, rot_z)
    return G


def stralkastarmast(F, namn, plats, sikte, hojd=16.0, energi=60000):
    g = F.grupp(namn)
    st = F.mat_metall((0.3, 0.31, 0.32), 0.5, rost=0.2)
    d = []
    # fackverksmast av fyra hörnrör
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.append(F.cylinder(namn + "_ror", 0.05, hojd, (sx * 0.35, sy * 0.35, hojd / 2), st, radie2=0.035))
    for z in range(1, int(hojd), 2):
        d.append(F.lada(namn + "_tvar", (0.75, 0.04, 0.04), (0, 0.35, z), st))
        d.append(F.lada(namn + "_tvar", (0.75, 0.04, 0.04), (0, -0.35, z), st))
        d.append(F.lada(namn + "_tvar", (0.04, 0.75, 0.04), (0.35, 0, z), st))
        d.append(F.lada(namn + "_tvar", (0.04, 0.75, 0.04), (-0.35, 0, z), st))
    d.append(F.lada(namn + "_ram", (2.6, 0.2, 1.3), (0, 0, hojd + 0.5), st))
    lamp = F.mat_ljus((1, 0.9, 0.72), 60)
    rikt = (Vector(sikte) - Vector(plats)).normalized()
    for i in range(3):
        for j in range(2):
            p = Vector((-0.85 + i * 0.85, -0.25, hojd + 0.2 + j * 0.6))
            d.append(F.cylinder(namn + "_lampa", 0.24, 0.12, p, lamp, rot=(math.pi / 2, 0, 0), sidor=16))
    F.koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, math.atan2(rikt.y, rikt.x) - math.pi / 2 + math.pi)
    top = Vector(plats) + Vector((0, 0, hojd + 0.5))
    F.ljus_spot(namn + "_ljus", top + rikt * 0.6, sikte, energi, (1, 0.88, 0.7), 34, 0.35, 0.6)
    return g


def _vat_betong(F, plattstorlek=7.5):
    """Våta betongplattor på ett flygfält: fogar, ton per platta, pölar som speglar (låg grovhet)."""
    m, nt, p = F._mat("vat_betong")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    vek = []
    fr = []
    for ax in ("X", "Y"):
        dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = plattstorlek
        nt.links.new(sep.outputs[ax], dv.inputs[0])
        fl = nt.nodes.new("ShaderNodeMath"); fl.operation = "FLOOR"
        nt.links.new(dv.outputs[0], fl.inputs[0])
        f = nt.nodes.new("ShaderNodeMath"); f.operation = "FRACT"
        nt.links.new(dv.outputs[0], f.inputs[0])
        # avstånd till fogen 0..0.5
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "PINGPONG"; a.inputs[1].default_value = 0.5
        nt.links.new(f.outputs[0], a.inputs[0])
        vek.append(fl); fr.append(a)
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(vek[0].outputs[0], cmb.inputs[0]); nt.links.new(vek[1].outputs[0], cmb.inputs[1])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "3D"
    nt.links.new(cmb.outputs[0], wn.inputs["Vector"])
    mn = nt.nodes.new("ShaderNodeMath"); mn.operation = "MINIMUM"
    nt.links.new(fr[0].outputs[0], mn.inputs[0]); nt.links.new(fr[1].outputs[0], mn.inputs[1])
    fog = F._ramp(nt, mn.outputs[0], [(0.0, (0.25, 0.25, 0.25)), (0.004, (1, 1, 1))])
    ton = F._ramp(nt, wn.outputs["Value"], [(0.0, (0.07, 0.07, 0.072)), (1.0, (0.13, 0.128, 0.125))])
    v = F._koord(nt, 1.0)
    grov = F._brus(nt, v, 0.9, 8, 0.6)
    fin = F._brus(nt, v, 40, 4, 0.6)
    smuts = F._ramp(nt, grov.outputs["Fac"], [(0.3, (0.6, 0.6, 0.6)), (0.7, (1.1, 1.1, 1.1))])
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.blend_type = "MULTIPLY"; m1.inputs["Factor"].default_value = 1
    nt.links.new(ton.outputs["Color"], m1.inputs[6]); nt.links.new(smuts.outputs["Color"], m1.inputs[7])
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs["Factor"].default_value = 1
    nt.links.new(m1.outputs[2], m2.inputs[6]); nt.links.new(fog.outputs["Color"], m2.inputs[7])
    nt.links.new(m2.outputs[2], p.inputs["Base Color"])
    # pölar: jämn övergång mellan blankt och matt
    pol = F._brus(nt, F._koord(nt, 0.12), 1.0, 5, 0.55)
    gr = F._ramp(nt, pol.outputs["Fac"], [(0.38, (0.03,) * 3), (0.55, (0.16,) * 3), (0.7, (0.45,) * 3)])
    nt.links.new(gr.outputs["Color"], p.inputs["Roughness"])
    F._bump(nt, p, fin.outputs["Fac"], 0.05, 0.01)
    return m


# ---------------------------------------------------------------------------
#  Scen 1: Heathrow, natt
# ---------------------------------------------------------------------------
def flygplats(F):
    """London Airport (Heathrow) en januarinatt 1963: vått plattformsgolv, dimma, strålkastare, BEA-plan."""
    rnd = random.Random(7)
    F.varld((0.010, 0.012, 0.018), 1.0)
    F.lada("plattan", (400, 400, 0.2), (0, 100, -0.1), _vat_betong(F), avfasning=0)
    # gul ledlinje och gula markljus
    gulfarg = F.mat_lack((0.55, 0.38, 0.04), 0.35)
    rikt = Vector((math.sin(-0.5), math.cos(-0.5), 0))
    bas = Vector((-6.0, 10.0, 0))
    F.lada("ledlinje", (0.2, 160, 0.006), bas + rikt * 70, gulfarg, rot=(0, 0, 0.5), avfasning=0)
    for k in range(0, 30):
        p = bas + rikt * (k * 5.5) + Vector((-3.0, 0, 0))
        F.cylinder("markljus_fot", 0.09, 0.12, (p.x, p.y, 0.06), F.mat_metall((0.3, 0.3, 0.3), 0.5))
        F.klot("markljus", 0.07, (p.x, p.y, 0.15), F.mat_ljus((1, 0.7, 0.15), 40))
        if k < 8:
            F.ljus_punkt("markljus_l", (p.x, p.y, 0.3), 3, (1, 0.7, 0.2), 0.05)
    for k in range(0, 14):
        p = Vector((-4 + k * 4.5, 70, 0))
        F.klot("markljus", 0.07, (p.x, p.y, 0.15), F.mat_ljus((1, 0.7, 0.15), 40))
    # avlägsna banljus i dimman
    for i in range(70):
        x = -150 + i * 5
        F.klot("banljus", 0.12, (x, 160 + 0.08 * x, 0.15), F.mat_ljus((1, 0.75, 0.3) if i % 5 else (0.3, 0.45, 1.0), 150))
    # snövallar längs plattans bortre kant och i förgrunden
    sno = F.mat_sno()
    for i in range(16):
        x = -70 + i * 9 + rnd.uniform(-2, 2)
        F.klot("snovall", 1.0, (x, 88 + rnd.uniform(-2, 2), -0.1), sno, skala=(rnd.uniform(4, 6), 1.6, 0.7))
    for (x, y, sx) in [(-8, 6.5, 2.2), (-5.8, 5.0, 1.0), (9, 8, 1.8)]:
        F.klot("snohog", 1.0, (x, y, -0.3), sno, skala=(sx, 0.9, 0.55))
    # --- flygplanet och trappan ---
    vr = math.radians(226)
    M = Matrix.Rotation(vr, 3, "Z")
    dorr = Vector((2.5, 24.0, 0))
    pp = dorr - M @ Vector((13.3, 1.75, 0))
    plan, dx = flygplan(F, pp, vr)
    F.yta(plan, "flygplanet")
    trappa = flygtrappa(F, pp, vr, dx)
    F.yta(trappa, "utgang:upp")
    # bagagevagn med väskor
    tv = F.grupp("bagagevagn")
    bm = F.mat_lack((0.25, 0.27, 0.24), 0.5)
    vd = [F.lada("bv_flak", (3.0, 1.4, 0.15), (0, 0, 0.55), bm), F.lada("bv_vagg", (3.0, 0.05, 0.5), (0, 0.7, 0.85), bm)]
    for i in range(3):
        vd.append(F.lada("bv_vaska", (0.7, 0.45, 0.4), (-1.0 + i * 0.9, 0, 0.83), F.mat_lader((0.15 + 0.05 * i, 0.09, 0.05))))
    for sx in (-1, 1):
        for sy in (-1, 1):
            vd.append(F.cylinder("bv_hjul", 0.22, 0.12, (sx * 1.1, sy * 0.65, 0.22), F.mat_enkel((0.02, 0.02, 0.02), 0.8), rot=(math.pi / 2, 0, 0)))
    F.koppla(vd, tv)
    tv.location = (-3.5, 27.0, 0)
    tv.rotation_euler = (0, 0, 0.9)

    # --- terminalen till vänster i bakgrunden ---
    ty0 = 48.0
    tx0, tx1 = -80.0, -10.0
    th = 8.0
    betong = F.mat_sten((0.42, 0.41, 0.39), 0.5, 0.85, 0.35)
    tg = F.grupp("terminalen")
    td = [F.lada("term_kropp", (tx1 - tx0, 16, th), ((tx0 + tx1) / 2, ty0 + 8, th / 2), betong, avfasning=0.02)]
    fl = F.mat_ljus((1.0, 0.76, 0.45), 1.1)
    mork = F.mat_enkel((0.03, 0.035, 0.04), 0.2)
    pelare = F.mat_sten((0.35, 0.34, 0.33), 1, 0.8, 0.2)
    for vaning, (zc, h) in enumerate([(1.7, 2.6), (5.4, 2.2)]):
        x = tx0 + 1.5
        while x < tx1 - 1.5:
            lit = rnd.random() < (0.8 if vaning == 0 else 0.5)
            td.append(F.lada("term_fonster", (2.6, 0.1, h), (x + 1.4, ty0 - 0.02, zc), fl if lit else mork, avfasning=0))
            x += 3.0
        x = tx0 + 1.5
        while x < tx1 - 1.0:
            td.append(F.lada("term_pelare", (0.35, 0.3, h + 0.3), (x, ty0 - 0.1, zc), pelare, avfasning=0.01))
            x += 3.0
    td.append(F.lada("term_takfot", (tx1 - tx0 + 1, 17, 0.5), ((tx0 + tx1) / 2, ty0 + 8, th + 0.25), betong, avfasning=0.03))
    td.append(F.lada("term_takfot_sno", (tx1 - tx0 + 1, 2.0, 0.22), ((tx0 + tx1) / 2, ty0 + 0.4, th + 0.6), sno, avfasning=0.08))
    td.append(F.lada("term_baldakin", (24, 4.0, 0.3), (-30, ty0 - 2.0, 3.6), betong, avfasning=0.02))
    td.append(F.lada("term_baldakin_sno", (24, 3.8, 0.12), (-30, ty0 - 2.0, 3.8), sno, avfasning=0.04))
    for i in range(5):
        td.append(F.cylinder("term_stod", 0.12, 3.6, (-41 + i * 5.5, ty0 - 3.7, 1.8), pelare))
    td.append(F.lada("torn", (6, 6, 14), (-16, ty0 + 6, 7), betong, avfasning=0.02))
    td.append(F.lada("torn_glas", (7.4, 7.4, 2.6), (-16, ty0 + 6, 15.4), F.mat_ljus((0.5, 0.7, 0.62), 0.8), avfasning=0.02))
    td.append(F.lada("torn_tak", (8.2, 8.2, 0.4), (-16, ty0 + 6, 16.9), betong, avfasning=0.02))
    td.append(F.lada("torn_tak_sno", (8.0, 8.0, 0.15), (-16, ty0 + 6, 17.15), sno, avfasning=0.05))
    td.append(F.cylinder("torn_antenn", 0.05, 4, (-15, ty0 + 6, 19.2), F.mat_metall()))
    td.append(F.klot("torn_hinderljus", 0.15, (-15, ty0 + 6, 21.3), F.mat_ljus((1, 0.05, 0.02), 50)))
    skyltm = F.mat_ljus((1.0, 0.9, 0.72), 4.0)
    td.append(F.text("term_skylt", "LONDON AIRPORT", (-38, ty0 - 0.3, th + 1.6), 1.6, skyltm, djup=0.05, typsnitt=TYPSNITT))
    td.append(F.lada("term_skyltstall", (18, 0.15, 0.1), (-38, ty0 + 0.1, th + 0.6), F.mat_metall((0.2, 0.2, 0.2), 0.5)))
    F.koppla(td, tg)
    F.yta(tg, "terminalen")
    F.ljus_yta("term_fonsterljus", (-40, ty0 - 1.5, 3.0), (-38, ty0 - 20, 0), (60, 4), 4000, (1, 0.78, 0.5))
    for i in range(4):
        F.lyktstolpe("term_lykta", (-36 + i * 7, ty0 - 7.5, 0), 5.0, 700, (1, 0.75, 0.45))

    # --- taxin vid terminalen (med tända lyktor) ---
    tx = taxi(F, "taxi", (-12.5, ty0 - 8.0, 0), rot_z=math.pi - 0.25, lyktor=True)
    F.yta(tx, "taxi")
    F.ljus_punkt("taxi_fyll", (-13.0, ty0 - 10, 3.5), 400, (1, 0.8, 0.55), 0.5)

    # --- strålkastarmaster ---
    stralkastarmast(F, "mast1", (-17.0, 30.0, 0), (6, 34, 2), 17, 60000)
    stralkastarmast(F, "mast2", (34.0, 30.0, 0), (10, 38, 3), 17, 50000)
    stralkastarmast(F, "mast3", (-40.0, 42.0, 0), (-18, 48, 0), 17, 30000)
    F.ljus_spot("framljus", (-14.0, -6.0, 15.0), (3.0, 26.0, 2.5), 45000, (0.85, 0.9, 1.0), 30, 0.5, 0.5)
    F.ljus_sol("natthimmel", (0.3, 1, -0.6), 0.04, (0.6, 0.7, 1.0), 10)
    F.dimma((260, 260, 40), (0, 100, 19.9), 0.011, (0.78, 0.8, 0.85), anisotropi=0.45, brus=0.5)

    _ljus_osynliga()
    F.kamera((0.0, 0.0, 1.62), (4.0, 30, 3.6), 28)
    F.exponering(0.6)
    return {}


# ---------------------------------------------------------------------------
#  Scen 2: skyddshuset i Kreuzberg
# ---------------------------------------------------------------------------
def _mat_blomtapet(F, skala=2.2, fukt=0.55):
    """Blommig tapet (bild från texturer/blomtapet.png) med box-projektion och fuktfläckar."""
    m, nt, p = F._mat("blomtapet")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (skala, skala, skala)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(TEX / "blomtapet.png"))
    t.projection = "BOX"
    t.projection_blend = 0.2
    nt.links.new(mp.outputs[0], t.inputs["Vector"])
    # fuktfläckar: bruna ringar, mest nära taket och golvet
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    n = F._brus(nt, F._koord(nt, 0.8), 1.6, 6, 0.65)
    zr = nt.nodes.new("ShaderNodeMapRange")
    zr.inputs["From Min"].default_value = 0.5; zr.inputs["From Max"].default_value = 1.6
    zr.inputs["To Min"].default_value = 0.0; zr.inputs["To Max"].default_value = 0.16
    nt.links.new(sep.outputs["Z"], zr.inputs["Value"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
    nt.links.new(n.outputs["Fac"], ad.inputs[0]); nt.links.new(zr.outputs["Result"], ad.inputs[1])
    flack = F._ramp(nt, ad.outputs[0], [(0.0, (1, 1, 1)), (0.66, (1, 1, 1)), (0.675, (0.6, 0.48, 0.32)),
                                        (0.7, (0.85, 0.76, 0.58)), (0.8, (0.75, 0.65, 0.48)), (1.0, (0.62, 0.52, 0.36))])
    blek = F._brus(nt, F._koord(nt, 1.0), 0.6, 4)
    blekr = F._ramp(nt, blek.outputs["Fac"], [(0.3, (0.8, 0.8, 0.8)), (0.7, (1.05, 1.03, 1.0))])
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.blend_type = "MULTIPLY"; m1.inputs["Factor"].default_value = 1
    nt.links.new(t.outputs["Color"], m1.inputs[6]); nt.links.new(flack.outputs["Color"], m1.inputs[7])
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs["Factor"].default_value = 1
    nt.links.new(m1.outputs[2], m2.inputs[6]); nt.links.new(blekr.outputs["Color"], m2.inputs[7])
    nt.links.new(m2.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.85
    fin = F._brus(nt, F._koord(nt, 1.0), 30, 4)
    F._bump(nt, p, fin.outputs["Fac"], 0.06, 0.005)
    return m


def _mat_kakel(F, farg=(0.62, 0.6, 0.5)):
    """Glaserat kakel till kakelugnen (kvadratiska plattor, krackelerad glasyr)."""
    m, nt, p = F._mat("kakel")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
    nt.links.new(sep.outputs["X"], ad.inputs[0]); nt.links.new(sep.outputs["Y"], ad.inputs[1])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(ad.outputs[0], cmb.inputs["X"]); nt.links.new(sep.outputs["Z"], cmb.inputs["Y"])
    b = nt.nodes.new("ShaderNodeTexBrick")
    b.offset = 0.0
    b.inputs["Scale"].default_value = 1.0
    b.inputs["Mortar Size"].default_value = 0.006
    b.inputs["Brick Width"].default_value = 0.2
    b.inputs["Row Height"].default_value = 0.2
    b.inputs["Color1"].default_value = (*farg, 1)
    b.inputs["Color2"].default_value = (*F._morka(farg, 0.85), 1)
    b.inputs["Mortar"].default_value = (0.35, 0.33, 0.3, 1)
    nt.links.new(cmb.outputs[0], b.inputs["Vector"])
    # mönster i varje platta (mörkare mitt)
    n = F._brus(nt, F._koord(nt, 1.0), 6, 6)
    r = F._ramp(nt, n.outputs["Fac"], [(0.3, (0.85, 0.85, 0.85)), (0.7, (1.0, 1.0, 1.0))])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1
    nt.links.new(b.outputs["Color"], mul.inputs[6]); nt.links.new(r.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.18
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1
    nt.links.new(b.outputs["Fac"], inv.inputs[1])
    F._bump(nt, p, inv.outputs[0], 0.4, 0.005)
    return m


def _osynlig(F):
    """Helt genomskinligt material: för generösa klickytor som inte ska synas i bilden."""
    m = bpy.data.materials.new("osynlig")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    t = nt.nodes.new("ShaderNodeBsdfTransparent")
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(t.outputs[0], o.inputs["Surface"])
    return m


def _osynlig_yta(F, namn, storlek, plats, id_, rot=(0, 0, 0)):
    o = F.lada(namn, storlek, plats, _osynlig(F), rot=rot, avfasning=0)
    o.visible_shadow = False
    o.visible_diffuse = False
    o.visible_glossy = False
    o.visible_transmission = False
    o.visible_volume_scatter = False
    F.yta(o, id_)
    return o


def _rok(F, plats, storlek, tathet=1.0):
    """Tunn, böljande cigarrettrök: brus som tunnas ut mot lådans kanter."""
    o = F.lada("rok", storlek, plats, avfasning=0)
    m = bpy.data.materials.new("rok")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = tuple(2 / s for s in storlek)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    nt.links.new(mp.outputs[0], ln.inputs[0])
    fall = nt.nodes.new("ShaderNodeMapRange")
    fall.inputs["From Min"].default_value = 1.0; fall.inputs["From Max"].default_value = 0.2
    nt.links.new(ln.outputs["Value"], fall.inputs["Value"])
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (9, 9, 3)
    nt.links.new(tc.outputs["Object"], mp2.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 6; nz.inputs["Distortion"].default_value = 1.5
    nt.links.new(mp2.outputs[0], nz.inputs["Vector"])
    nr = nt.nodes.new("ShaderNodeMapRange")
    nr.inputs["From Min"].default_value = 0.5; nr.inputs["From Max"].default_value = 0.75
    nt.links.new(nz.outputs["Fac"], nr.inputs["Value"])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"
    nt.links.new(fall.outputs["Result"], mu.inputs[0]); nt.links.new(nr.outputs["Result"], mu.inputs[1])
    mu2 = nt.nodes.new("ShaderNodeMath"); mu2.operation = "MULTIPLY"; mu2.inputs[1].default_value = tathet
    nt.links.new(mu.outputs[0], mu2.inputs[0])
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (0.8, 0.82, 0.86, 1)
    nt.links.new(mu2.outputs[0], v.inputs["Density"])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    o.data.materials.append(m)
    o["volym"] = True
    F.kartdold(o)
    return o


def kakelugn(F, namn, plats, rot_z=0.0):
    g = F.grupp(namn)
    kak = _mat_kakel(F, (0.5, 0.5, 0.4))
    mas = F.mat_metall((0.55, 0.42, 0.22), 0.35, rost=0.15)
    d = [F.lada(namn + "_sockel", (0.92, 0.66, 0.25), (0, 0, 0.125), kak, avfasning=0.02),
         F.lada(namn + "_kropp", (0.84, 0.6, 1.75), (0, 0, 1.12), kak, avfasning=0.01),
         F.lada(namn + "_gesims", (0.94, 0.7, 0.14), (0, 0, 2.06), kak, avfasning=0.04),
         F.lada(namn + "_ovre", (0.78, 0.55, 0.5), (0, 0, 2.38), kak, avfasning=0.01),
         F.lada(namn + "_krona", (0.9, 0.66, 0.12), (0, 0, 2.69), kak, avfasning=0.04)]
    d.append(F.lada(namn + "_lucka", (0.3, 0.03, 0.26), (0, -0.31, 0.55), mas, avfasning=0.01))
    d.append(F.lada(namn + "_lucka2", (0.26, 0.03, 0.2), (0, -0.31, 1.12), mas, avfasning=0.01))
    d.append(F.cylinder(namn + "_vred", 0.015, 0.06, (0.1, -0.34, 0.55), mas, rot=(math.pi / 2, 0, 0)))
    F.koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def filmlasare(F, namn, plats, rot_z=0.0):
    """Mikrofilmläsare: fot med filmhållare, pelare, huv med matt skärm som lyser svagt."""
    g = F.grupp(namn)
    gra = F.mat_lack((0.22, 0.25, 0.23), 0.5)
    svart = F.mat_lack((0.03, 0.03, 0.03), 0.35)
    krom = F.mat_metall((0.75, 0.75, 0.75), 0.2)
    d = [F.lada(namn + "_fot", (0.42, 0.4, 0.09), (0, 0, 0.045), gra, avfasning=0.015),
         F.lada(namn + "_filmbord", (0.3, 0.2, 0.02), (0, -0.04, 0.1), F.mat_glas((0.8, 0.85, 0.8), 0.05), avfasning=0.003),
         F.lada(namn + "_pelare", (0.12, 0.1, 0.5), (0, 0.15, 0.33), gra, avfasning=0.02),
         F.lada(namn + "_huv", (0.44, 0.34, 0.36), (0, 0.04, 0.62), gra, rot=(0.25, 0, 0), avfasning=0.03),
         F.lada(namn + "_skarm", (0.36, 0.01, 0.28), (0, -0.14, 0.6), F.mat_ljus((0.6, 0.78, 0.62), 0.3), rot=(0.25, 0, 0), avfasning=0.0),
         F.cylinder(namn + "_lins", 0.035, 0.14, (0, -0.02, 0.2), svart),
         F.cylinder(namn + "_linsring", 0.04, 0.02, (0, -0.02, 0.15), krom)]
    for s in (-1, 1):
        d.append(F.cylinder(namn + "_spole", 0.04, 0.03, (s * 0.17, -0.04, 0.13), svart, rot=(0, math.pi / 2, 0)))
        d.append(F.cylinder(namn + "_ratt", 0.018, 0.03, (s * 0.22, -0.05, 0.05), krom, rot=(0, math.pi / 2, 0)))
    d.append(F.ljus_yta(namn + "_skarmljus", (0, -0.17, 0.6), (0, -1.0, 0.4), (0.3, 0.24), 0.6, (0.7, 0.9, 0.72)))
    F.koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def telefon(F, namn, plats, rot_z=0.0):
    g = F.grupp(namn)
    bak = F.mat_lack((0.012, 0.012, 0.012), 0.2)
    vit = F.mat_lack((0.8, 0.78, 0.7), 0.3)
    d = [_rundad(F, namn + "_kropp", (0.2, 0.22, 0.09), (0, 0, 0.045), bak, 0.03),
         _rundad(F, namn + "_topp", (0.16, 0.14, 0.05), (0, 0.01, 0.1), bak, 0.02),
         F.cylinder(namn + "_fingerskiva", 0.055, 0.012, (0, -0.07, 0.085), vit, rot=(-0.5, 0, 0)),
         F.cylinder(namn + "_fingerskiva_m", 0.022, 0.016, (0, -0.072, 0.087), bak, rot=(-0.5, 0, 0)),
         _rundad(F, namn + "_lur", (0.24, 0.05, 0.04), (0, 0.02, 0.14), bak, 0.018)]
    for s in (-1, 1):
        d.append(_rundad(F, namn + "_lurande", (0.06, 0.07, 0.045), (s * 0.11, 0.02, 0.13), bak, 0.02))
    # sladd
    for i in range(6):
        d.append(F.cylinder(namn + "_sladd", 0.005, 0.07, (0.1 + i * 0.05, 0.1 + 0.02 * math.sin(i), 0.006), bak, rot=(0, math.pi / 2, 0.4 * math.sin(i)), sidor=8))
    F.koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def lador_skap(F, namn, plats, rot_z=0.0):
    """Gammalt skåp med många små lådor (framsida mot -Y innan rot_z)."""
    g = F.grupp(namn)
    tra = F.mat_tra((0.2, 0.11, 0.05), 2.0, 0.45)
    mork = F.mat_tra((0.13, 0.07, 0.03), 2.0, 0.5)
    mas = F.mat_metall((0.6, 0.45, 0.22), 0.35, rost=0.1)
    pap = F.mat_papper((0.8, 0.76, 0.62))
    B, D, H = 1.05, 0.45, 1.3
    d = [F.lada(namn + "_stomme", (B, D, H), (0, 0, H / 2 + 0.08), mork, avfasning=0.01),
         F.lada(namn + "_skiva", (B + 0.06, D + 0.04, 0.04), (0, -0.01, H + 0.1), tra, avfasning=0.01),
         F.lada(namn + "_sockel", (B + 0.03, D + 0.02, 0.09), (0, -0.005, 0.045), mork, avfasning=0.005)]
    nx, nz = 3, 5
    for i in range(nx):
        for j in range(nz):
            x = -B / 2 + (i + 0.5) * B / nx
            z = 0.1 + (j + 0.5) * (H - 0.04) / nz
            w, h = B / nx - 0.03, (H - 0.04) / nz - 0.03
            ut = 0.0 if (i, j) != (1, 2) else 0.06    # en låda står lite utdragen
            d.append(F.lada(namn + "_lada", (w, 0.025, h), (x, -D / 2 - 0.005 - ut, z), tra, avfasning=0.006))
            d.append(F.klot(namn + "_knopp", 0.016, (x, -D / 2 - 0.03 - ut, z - 0.02), mas))
            d.append(F.lada(namn + "_etikett", (0.07, 0.004, 0.03), (x, -D / 2 - 0.02 - ut, z + 0.04), pap, avfasning=0))
    F.koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def gastbok(F, namn, plats, rot_z=0.0):
    """Uppslagen inbunden gästbok med penna."""
    g = F.grupp(namn)
    parm = F.mat_tyg((0.12, 0.05, 0.04), 0.2, 300)
    pap = F.mat_papper((0.82, 0.78, 0.66), 0.85)
    blackm = F.mat_enkel((0.05, 0.05, 0.12), 0.6)
    d = []
    for s in (-1, 1):
        d.append(F.lada(namn + "_parm", (0.215, 0.3, 0.006), (s * 0.108, 0, 0.003), parm, rot=(0, s * 0.04, 0), avfasning=0.002))
        d.append(F.lada(namn + "_sidor", (0.2, 0.285, 0.018), (s * 0.103, 0, 0.016), pap, rot=(0, s * 0.06, 0), avfasning=0.004))
        # handskrivna rader
        for k in range(11):
            ln = 0.15 if k % 4 != 3 else 0.09
            d.append(F.lada(namn + "_rad", (ln, 0.004, 0.0008), (s * 0.103 - (0.15 - ln) / 2, 0.11 - k * 0.022, 0.026 + 0.005 * (s * 0.103 + 0.1) * 0),
                            blackm, rot=(0, s * 0.06, 0), avfasning=0))
    d.append(F.cylinder(namn + "_rygg", 0.012, 0.3, (0, 0, 0.01), parm, rot=(math.pi / 2, 0, 0)))
    # reservoarpenna
    d.append(F.cylinder(namn + "_penna", 0.006, 0.14, (0.06, -0.02, 0.034), F.mat_lack((0.02, 0.02, 0.02), 0.2), rot=(math.pi / 2, 0, 0.6)))
    d.append(F.cylinder(namn + "_pennclip", 0.0065, 0.02, (0.1, 0.035, 0.034), F.mat_metall((0.75, 0.6, 0.3), 0.2), rot=(math.pi / 2, 0, 0.6)))
    F.koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def skyddshuset(F):
    """Skyddshuset i Kreuzberg: lägenhet högst upp i ett hyreshus, utsikt mot Muren. Kväll, januari 1963."""
    rnd = random.Random(11)
    B, D, H = 4.8, 5.2, 3.2
    tapet = _mat_blomtapet(F)
    golv = F.mat_golvplank((0.16, 0.09, 0.05), 0.13, 0.7)
    r = F.rum(B, D, H, golv, tapet, tak=F.mat_puts((0.62, 0.6, 0.53), 0.35), utan=("fram",),
              listmat=F.mat_lack((0.42, 0.38, 0.3), 0.5))
    # stuckatur/taklist
    F.lada("taklist_bak", (B, 0.12, 0.12), (0, D - 0.06, H - 0.06), F.mat_puts((0.6, 0.58, 0.5), 0.3), avfasning=0.03)
    F.lada("taklist_h", (0.12, D, 0.12), (B / 2 - 0.06, D / 2, H - 0.06), F.mat_puts((0.6, 0.58, 0.5), 0.3), avfasning=0.03)
    # fönstret i bakväggen (stort, tvåluftsfönster)
    fx, fz, fb, fh = -0.3, 1.82, 1.6, 2.25
    F.hal(r["vagg_bak"], (fx, D, fz), (fb, 0.6, fh))
    ram = F.mat_lack((0.62, 0.6, 0.53), 0.5)
    fon = F.grupp("fonstret")
    fd = [F.fonster("fonster_inre", (fx, D + 0.0, fz), fb, fh, sprojs=(2, 2), ram=ram, glas=F.mat_glas(smuts=0.03))]
    fd.append(F.lada("fonsterbank", (fb + 0.16, 0.3, 0.04), (fx, D - 0.1, fz - fh / 2 - 0.02), F.mat_tra((0.3, 0.22, 0.14), 2, 0.5), avfasning=0.01))
    nisch = F.mat_puts((0.5, 0.48, 0.42), 0.3)
    for s in (-1, 1):
        fd.append(F.lada("fonsternisch", (0.04, 0.5, fh), (fx + s * (fb / 2 + 0.02), D + 0.08, fz), nisch, avfasning=0))
    fd.append(F.lada("fonsternisch_o", (fb + 0.08, 0.5, 0.04), (fx, D + 0.08, fz + fh / 2 + 0.02), nisch, avfasning=0))
    fd.append(F.lada("snö_ute_bleck", (fb, 0.2, 0.05), (fx, D + 0.35, fz - fh / 2 + 0.01), F.mat_sno(), avfasning=0.02))
    F.koppla(fd, fon)
    # gardiner (slitna, halvt fördragna)
    tyg = F.mat_tyg((0.42, 0.38, 0.3), 0.3)
    for s, bb in ((-1, 0.38), (1, 0.3)):
        gd = F.lada("gardin", (bb, 0.05, 2.65), (fx + s * (fb / 2 + 0.08), D - 0.12, 1.75), tyg, avfasning=0.02)
        m = gd.modifiers.new("veck", "WAVE"); m.use_x = True; m.use_y = False
        m.height = 0.03; m.width = 0.1; m.narrowness = 1.2
    F.cylinder("gardinstang", 0.012, fb + 1.0, (fx, D - 0.12, 3.1), F.mat_metall((0.5, 0.4, 0.25), 0.4), rot=(0, math.pi / 2, 0))
    # element under fönstret
    for i in range(10):
        F.lada("element", (0.05, 0.08, 0.55), (fx - 0.5 + i * 0.11, D - 0.08, 0.42), F.mat_lack((0.55, 0.53, 0.47), 0.5), avfasning=0.015)

    # --- utsikten: Muren, dödsremsan, vakttorn, Östberlin ---
    ute = []
    zm = -5.5                     # gatans nivå under lägenhetens golv
    sno = F.mat_sno()
    ute.append(F.lada("ute_mark", (300, 200, 0.2), (0, D + 100, zm - 0.1), F.mat_gata((0.3, 0.3, 0.32), 0.3, sno=0.8), avfasning=0))
    # västra gatan nedanför och ett hustak i förgrunden
    ute.append(F.lada("ute_takkant", (40, 3, 0.4), (0, D + 2.5, -0.9), F.mat_sten((0.3, 0.29, 0.28), 1), avfasning=0.02))
    ute.append(F.lada("ute_takkant_sno", (40, 2.6, 0.25), (0, D + 2.6, -0.6), sno, avfasning=0.08))
    # Muren: betongplattor/block med taggtråd på Y-konsoler
    ym = D + 38
    murbetong = F.mat_sten((0.5, 0.49, 0.46), 0.7, 0.9, 0.35)
    for i in range(-30, 31):
        x = i * 2.0
        hojd = 3.2 + rnd.uniform(-0.05, 0.05)
        ute.append(F.lada("muren", (1.98, 0.4, hojd), (x, ym, zm + hojd / 2), murbetong, avfasning=0.02))
        ute.append(F.lada("muren_sno", (1.98, 0.42, 0.06), (x, ym, zm + hojd + 0.03), sno, avfasning=0.02))
        if i % 1 == 0:
            st = F.mat_metall((0.2, 0.18, 0.16), 0.6, 0.4)
            for s in (-1, 1):
                ute.append(F.lada("murkonsol", (0.04, 0.04, 0.6), (x, ym + s * 0.18, zm + hojd + 0.27), st, rot=(s * 0.5, 0, 0), avfasning=0))
    trad = F.mat_metall((0.25, 0.23, 0.2), 0.5, 0.3)
    for s in (-1, 1):
        for k in range(3):
            ute.append(F.cylinder("taggtrad", 0.008, 124, (0, ym + s * (0.25 + 0.04 * k), zm + 3.35 + k * 0.14 + 0.0), trad, rot=(0, math.pi / 2, 0), sidor=6))
    # dödsremsan: lyktor på stolpar längs remsan
    for i in range(-6, 7):
        x = i * 9.0 + 3
        ute.append(F.cylinder("remsa_stolpe", 0.06, 5.5, (x, ym + 9, zm + 2.75), F.mat_lack((0.2, 0.2, 0.2), 0.5)))
        ute.append(F.lada("remsa_lampa", (0.5, 0.25, 0.12), (x, ym + 8.7, zm + 5.5), F.mat_ljus((1.0, 0.82, 0.55), 25), avfasning=0.03))
        F.ljus_spot("remsa_ljus", (x, ym + 8.6, zm + 5.3), (x, ym + 7.5, zm), 700, (1.0, 0.82, 0.55), 75, 0.5, 0.2)
    # en bakre mur/staket och spanska ryttare på remsan
    for i in range(-15, 16):
        x = i * 4.0
        ute.append(F.lada("bakre_staket", (3.95, 0.1, 2.0), (x, ym + 22, zm + 1.0), F.mat_metall((0.22, 0.22, 0.2), 0.7, 0.2), avfasning=0))
    for i in range(10):
        x = -24 + i * 5.5 + rnd.uniform(-1, 1)
        for k in range(3):
            a = k * math.pi / 3
            ute.append(F.lada("ryttare", (1.4, 0.08, 0.08), (x, ym + 13, zm + 0.45), st, rot=(a, 0.3, 0.2), avfasning=0))
    # vakttorn (fyrkantigt, med glasad hytt)
    vtx, vty = 9.0, ym + 15
    vb = F.mat_sten((0.42, 0.41, 0.39), 0.8, 0.85, 0.3)
    ute.append(F.lada("vakttorn", (2.2, 2.2, 9.0), (vtx, vty, zm + 4.5), vb, avfasning=0.02))
    ute.append(F.lada("vakttorn_hytt", (3.0, 3.0, 1.6), (vtx, vty, zm + 9.8), F.mat_ljus((0.6, 0.55, 0.4), 0.25), avfasning=0.02))
    for s in (-1, 1):
        for t in (-1, 1):
            ute.append(F.lada("vakttorn_hornstolpe", (0.15, 0.15, 1.6), (vtx + s * 1.45, vty + t * 1.45, zm + 9.8), vb, avfasning=0))
    ute.append(F.lada("vakttorn_tak", (3.4, 3.4, 0.3), (vtx, vty, zm + 10.75), vb, avfasning=0.02))
    ute.append(F.lada("vakttorn_tak_sno", (3.3, 3.3, 0.12), (vtx, vty, zm + 10.95), sno, avfasning=0.04))
    ute.append(F.cylinder("strålkastare", 0.28, 0.4, (vtx - 1.2, vty - 1.6, zm + 11.3), F.mat_metall((0.3, 0.3, 0.3), 0.4), rot=(1.2, 0, 0.7)))
    ute.append(F.cylinder("strålkastare_glas", 0.25, 0.05, (vtx - 1.32, vty - 1.78, zm + 11.22), F.mat_ljus((1, 0.95, 0.85), 80), rot=(1.2, 0, 0.7)))
    sv_fran, sv_mal = Vector((vtx - 1.32, vty - 1.78, zm + 11.22)), Vector((vtx + 22, ym - 1, zm))
    sv_fran = sv_fran + (sv_mal - sv_fran).normalized() * 0.45   # framför glaset, inte inne i höljet
    F.ljus_spot("svepljus", tuple(sv_fran), tuple(sv_mal), 250000, (0.9, 0.95, 1.0), 7, 0.3, 0.1)
    # gatlyktor på västsidan som lyser upp Murens framsida
    for i in range(-4, 5):
        x = i * 12.0 - 2
        ute.append(F.cylinder("vast_stolpe", 0.07, 5.0, (x, ym - 8, zm + 2.5), F.mat_lack((0.2, 0.2, 0.2), 0.5)))
        ute.append(F.lada("vast_lampa", (0.5, 0.3, 0.12), (x, ym - 7.7, zm + 5.0), F.mat_ljus((1.0, 0.9, 0.75), 25), avfasning=0.03))
        F.ljus_spot("vast_ljus", (x, ym - 7.6, zm + 4.8), (x, ym - 0.5, zm + 1.2), 2500, (1.0, 0.9, 0.75), 80, 0.6, 0.2)
    # Östberlins fasader bortom
    for i in range(-5, 6):
        x = i * 16 + rnd.uniform(-2, 2)
        hh = rnd.uniform(15, 20)
        yy = ym + 45 + rnd.uniform(0, 8)
        ute.append(F.lada("osthus", (15.5, 12, hh), (x, yy, zm + hh / 2), F.mat_puts((0.22, 0.21, 0.2), 0.4), avfasning=0.02))
        ute.append(F.lada("osthus_sno", (15.6, 12, 0.3), (x, yy, zm + hh + 0.15), sno, avfasning=0.05))
        for j in range(4):
            for k in range(5):
                if rnd.random() < 0.12:
                    ute.append(F.lada("osthus_fonster", (1.1, 0.1, 1.5), (x - 6 + k * 3, yy - 6.05, zm + 3 + j * 3.4),
                                      F.mat_ljus((1, 0.72, 0.4), rnd.uniform(0.6, 1.4)), avfasning=0))
                else:
                    ute.append(F.lada("osthus_fonster", (1.1, 0.1, 1.5), (x - 6 + k * 3, yy - 6.05, zm + 3 + j * 3.4),
                                      F.mat_enkel((0.02, 0.02, 0.025), 0.2), avfasning=0))
        if i % 2 == 0:
            ute.append(F.lada("osthus_skorsten", (0.8, 0.6, 2.0), (x + 3, yy + 2, zm + hh + 1.0), F.mat_tegel(), avfasning=0.02))
    # fallande snö utanför
    flinga = F.mat_ljus((0.85, 0.88, 0.95), 0.5)
    for i in range(160):
        avst = rnd.uniform(6.0, 30)
        F.kartdold(F.klot("snoflinga", rnd.uniform(0.012, 0.022), (rnd.uniform(-0.6, 0.6) * avst + fx, D + avst, rnd.uniform(-0.4, 0.35) * avst + 2),
                          flinga, delning=1))
    uteg = F.grupp("utsikten")
    F.koppla(ute, uteg)
    F.yta(uteg, "sh_fonster")
    F.yta(fon, "sh_fonster")
    F.dimma((200, 140, 40), (0, D + 0.4 + 70, zm + 18), 0.011, (0.75, 0.8, 0.9), anisotropi=0.5, brus=0.4)
    himmel = F.ljus_yta("kvallshimmel", (fx, D - 0.25, fz), (fx + 0.3, D - 3, 0.6), (fb, fh), 25, (0.55, 0.65, 1.0))
    himmel.visible_glossy = False
    himmel.visible_transmission = False
    F.ljus_sol("nattljus", (0.2, -1, -0.6), 0.03, (0.6, 0.7, 1.0), 10)
    F.varld((0.02, 0.026, 0.045), 1.0)

    # --- kakelugnen i hörnet till vänster ---
    ku = kakelugn(F, "kakelugn", (-B / 2 + 0.5, D - 0.4, 0), rot_z=0.0)

    # --- skrivbordet till höger om fönstret med mikrofilmläsaren ---
    bx, by = 1.68, D - 0.42
    bord = F.skrivbord("skrivbord", (bx, by, 0), 1.25, 0.68, rot_z=0.0, tra=F.mat_tra((0.17, 0.09, 0.045), 1.5, 0.35))
    bz = 0.76
    las = filmlasare(F, "filmlasaren", (bx - 0.05, by + 0.05, bz), rot_z=-0.25)
    F.yta(las, "filmlasare")
    lampa = F.lampa_bord("bordslampa", (bx - 0.48, by + 0.1, bz), energi=30, rot_z=0.5)
    # skrivbordsklocka (mässing) med urtavla
    kl = F.grupp("klocka")
    mas = F.mat_metall((0.65, 0.5, 0.25), 0.25)
    kd = [F.lada("klocka_hus", (0.12, 0.07, 0.15), (0, 0, 0.075), mas, avfasning=0.01),
          F.cylinder("klocka_tavla", 0.042, 0.005, (0, -0.036, 0.085), F.mat_lack((0.85, 0.82, 0.72), 0.3), rot=(math.pi / 2, 0, 0)),
          F.lada("klocka_visare1", (0.004, 0.002, 0.032), (0.005, -0.04, 0.095), F.mat_enkel((0.02, 0.02, 0.02)), rot=(0, 0.6, 0), avfasning=0),
          F.lada("klocka_visare2", (0.004, 0.002, 0.024), (-0.008, -0.04, 0.08), F.mat_enkel((0.02, 0.02, 0.02)), rot=(0, 2.2, 0), avfasning=0),
          F.lada("klocka_handtag", (0.08, 0.01, 0.01), (0, 0, 0.165), mas, avfasning=0.003)]
    F.koppla(kd, kl)
    kl.location = (bx + 0.4, by + 0.15, bz)
    kl.rotation_euler = (0, 0, -0.35)
    # papper och mappar på bordet
    F.lada("mapp", (0.24, 0.32, 0.015), (bx - 0.25, by - 0.18, bz + 0.008), F.mat_papper((0.6, 0.5, 0.32)), rot=(0, 0, 0.2), avfasning=0.002)
    F.lada("papper", (0.21, 0.29, 0.004), (bx - 0.22, by - 0.2, bz + 0.018), F.mat_papper((0.85, 0.83, 0.75)), rot=(0, 0, 0.35), avfasning=0)
    F.stol("skrivbordsstol", (bx - 0.05, by - 0.7, 0), rot_z=math.pi + 0.35)

    # --- skåpet med lådor vid högra väggen ---
    sk = lador_skap(F, "skapet", (B / 2 - 0.25, 3.25, 0), rot_z=-math.pi / 2)
    F.yta(sk, "skap")
    # på skåpet: en liten lampa med tygskärm och en plåtlåda
    F.cylinder("skaplampa_fot", 0.06, 0.25, (B / 2 - 0.25, 3.0, 1.42 + 0.125), F.mat_lack((0.3, 0.25, 0.15), 0.4))
    F.cylinder("skaplampa_skarm", 0.15, 0.2, (B / 2 - 0.25, 3.0, 1.42 + 0.35), F.mat_tyg((0.75, 0.6, 0.38), 0.1), radie2=0.1)
    F.ljus_punkt("skaplampa_ljus", (B / 2 - 0.25, 3.0, 1.42 + 0.32), 18, (1, 0.72, 0.42), 0.05)
    F.lada("platlada", (0.3, 0.2, 0.12), (B / 2 - 0.25, 3.5, 1.42 + 0.06), F.mat_metall((0.3, 0.32, 0.28), 0.5, 0.3), avfasning=0.008)

    # --- dörren i högra väggen ---
    dy = 1.95
    F.hal(r["vagg_h"], (B / 2, dy, 1.05), (0.4, 0.98, 2.12))
    dorr, blad = F.dorr("dorren", (B / 2 - 0.03, dy, 0), 0.9, 2.1, rot_z=math.pi / 2, mat=F.mat_lack((0.32, 0.27, 0.2), 0.5),
                        karm=F.mat_lack((0.38, 0.33, 0.25), 0.5))
    F.yta(dorr, "utgang:ut")
    F.lada("trapphus", (0.1, 1.2, 2.3), (B / 2 + 0.8, dy, 1.1), F.mat_puts((0.3, 0.28, 0.24)))

    # --- runda bordet med gästboken, flaska, glas och askkopp ---
    tx, ty = 0.15, 2.5
    tra = F.mat_tra((0.16, 0.085, 0.04), 1.5, 0.35)
    F.cylinder("bord_skiva", 0.56, 0.04, (tx, ty, 0.74), tra, sidor=64, avfasning=0.01)
    F.cylinder("bord_fot", 0.05, 0.7, (tx, ty, 0.37), tra)
    F.cylinder("bord_bas", 0.28, 0.04, (tx, ty, 0.03), tra, radie2=0.22)
    F.cylinder("bord_duk", 0.24, 0.003, (tx + 0.02, ty - 0.08, 0.762), F.mat_tyg((0.75, 0.72, 0.62), 0.1, 400), sidor=48)
    bok = gastbok(F, "gastboken", (tx - 0.04, ty - 0.12, 0.762), rot_z=0.35)
    F.yta(bok, "gastbok")
    tel = telefon(F, "telefonen", (tx - 0.36, ty + 0.0, 0.762), rot_z=0.5)
    F.yta(tel, "telefon")
    _osynlig_yta(F, "telefon_yta", (0.3, 0.3, 0.2), (tx - 0.36, ty + 0.0, 0.86), "telefon", rot=(0, 0, 0.5))
    _osynlig_yta(F, "gastbok_yta", (0.5, 0.42, 0.14), (tx - 0.04, ty - 0.12, 0.83), "gastbok", rot=(0, 0, 0.35))
    flaskglas = F.mat_glas((0.75, 0.6, 0.35), 0.02)
    F.cylinder("flaska", 0.04, 0.22, (tx + 0.22, ty + 0.2, 0.87), flaskglas)
    F.cylinder("flaska_hals", 0.015, 0.09, (tx + 0.22, ty + 0.2, 1.02), flaskglas, radie2=0.012)
    F.cylinder("flaska_innehall", 0.036, 0.14, (tx + 0.22, ty + 0.2, 0.83), F.mat_glas((0.75, 0.45, 0.15), 0.02))
    F.lada("flaska_etikett", (0.06, 0.003, 0.07), (tx + 0.22, ty + 0.16, 0.88), F.mat_papper((0.8, 0.75, 0.55)), avfasning=0)
    for (gx, gy) in ((tx + 0.3, ty + 0.02), (tx + 0.08, ty + 0.28)):
        F.cylinder("glas", 0.03, 0.08, (gx, gy, 0.8), F.mat_glas((0.95, 0.97, 0.97), 0.02), radie2=0.034)
    F.cylinder("glas_skvatt", 0.026, 0.02, (tx + 0.3, ty + 0.02, 0.775), F.mat_glas((0.75, 0.45, 0.15), 0.02))
    ask = F.cylinder("askkopp", 0.06, 0.025, (tx - 0.12, ty + 0.36, 0.775), F.mat_glas((0.55, 0.6, 0.55), 0.1), avfasning=0.008)
    for k in range(4):
        a = k * 1.4
        F.cylinder("fimp", 0.004, 0.035, (tx - 0.12 + 0.03 * math.cos(a), ty + 0.36 + 0.03 * math.sin(a), 0.792), F.mat_papper((0.85, 0.82, 0.75)),
                   rot=(math.pi / 2 - 0.2, 0, a), sidor=8)
    F.lada("cigarrettpaket", (0.055, 0.085, 0.02), (tx + 0.05, ty + 0.42, 0.773), F.mat_lack((0.6, 0.55, 0.42), 0.4), rot=(0, 0, 0.3), avfasning=0.003)
    for (cx, cy, cr) in ((tx - 0.62, ty + 0.3, 2.2), (tx + 0.6, ty + 0.25, -2.3)):
        F.stol("stol", (cx, cy, 0), rot_z=cr)
    # matta
    F.lada("matta", (2.2, 1.7, 0.01), (tx, ty, 0.005), F.mat_tyg((0.24, 0.12, 0.08), 0.2, 60), avfasning=0.003)

    # --- Harry Lowe vid fönstret ---
    lowe = F.figur("lowe", (0.28, D - 0.5, 0), rot_z=math.radians(-125), hojd=1.8, rock=(0.3, 0.28, 0.25), hatt=False,
                   har=(0.05, 0.04, 0.035), hud=(0.55, 0.4, 0.32), krage=False, scarf=(0.72, 0.7, 0.66), armar="fickor",
                   byxor=(0.12, 0.12, 0.13), rocklangd=0.75, huvudvridning=0.15)
    huvud = bpy.data.objects["lowe_huvudgrupp"]
    bpy.context.view_layer.update()
    mw = huvud.matrix_world
    k = 1.8 / 1.78
    mun = mw @ Vector((0.012, -0.095 * k, -0.045 * k))
    fram = (mw.to_3x3() @ Vector((0, -1, -0.15))).normalized()
    cig = F.cylinder("cigarrett", 0.0045, 0.07, mun + fram * 0.035, F.mat_papper((0.9, 0.88, 0.82)), sidor=8)
    cig.rotation_euler = fram.to_track_quat("Z", "Y").to_euler()
    glod = F.klot("glod", 0.0055, mun + fram * 0.072, F.mat_ljus((1, 0.35, 0.05), 30))
    gl = F.ljus_punkt("glodljus", mun + fram * 0.08, 0.15, (1, 0.4, 0.1), 0.01)
    F.koppla([cig, glod, gl], lowe)
    F.yta(lowe, "lowe")
    # cigarrettrök: en tunn, böljande volym ovanför
    _rok(F, mun + Vector((0.02, 0.0, 0.42)), (0.3, 0.3, 0.8), 4.0)

    # takets lampa (släckt) och luften
    F.taklampa("taklampa", (0.2, 2.7, H), energi=0)
    F.dimma((B, D, H), (0, D / 2, H / 2), 0.015, (0.85, 0.85, 0.85), anisotropi=0.4)
    F.ljus_yta("fyll", (-0.5, 0.4, 2.6), (0.5, 3, 1), (1.2, 1.2), 8, (1, 0.8, 0.6))

    _ljus_osynliga()
    F.kamera((-1.62, 0.3, 1.62), (1.4, D, 1.12), 22)
    F.exponering(1.2)
    return {}


SCENER = {"flygplats": flygplats, "skyddshuset": skyddshuset}
