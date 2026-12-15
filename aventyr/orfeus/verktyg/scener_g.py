"""Scener: kaféet i Östberlin, Glienicke-bron i gryningen och startbilderna (splash)."""
import math
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix

TEX = Path(__file__).resolve().parent / "texturer"


# ---------------------------------------------------------------------------
#  Hjälpfunktioner
# ---------------------------------------------------------------------------
def _lokalt(objs, foralder):
    """Gör objekten till barn av foralder och tolkar deras nuvarande plats som lokal (i förälderns system)."""
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        o.parent = foralder
        o.matrix_parent_inverse = Matrix.Identity(4)
    return foralder


def _osynlig(o):
    """Ljuskällan syns inte direkt för kameran (inte heller genom glas eller i speglar)."""
    for attr in ("visible_camera", "visible_transmission", "visible_glossy"):
        if hasattr(o, attr):
            setattr(o, attr, False)
    return o


def _balkar(F, namn, lista, mat):
    """Många rätblock (balkar) i ett enda nät. lista = [(p1, p2, bredd, hojd), ...]."""
    bm = bmesh.new()
    for p1, p2, b, h in lista:
        p1, p2 = Vector(p1), Vector(p2)
        d = p2 - p1
        L = d.length
        if L < 1e-6:
            continue
        upp = "X" if abs(d.normalized().z) > 0.95 else "Y"   # lokala Y (hojd) uppåt
        q = d.to_track_quat("Z", upp)
        M = Matrix.Translation((p1 + p2) / 2) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((b, h, L, 1))
        bmesh.ops.create_cube(bm, size=1, matrix=M)
    me = bpy.data.meshes.new(namn)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(namn, me)
    bpy.context.scene.collection.objects.link(o)
    if mat:
        me.materials.append(mat)
    return o


def _flingor(namn, antal, mn, mx, storlek, mat, seed=5):
    """Snöflingor: små tetraedrar utspridda i lådan mn..mx (ett nät)."""
    r = random.Random(seed)
    verts, faces = [], []
    for _ in range(antal):
        c = Vector((r.uniform(mn[0], mx[0]), r.uniform(mn[1], mx[1]), r.uniform(mn[2], mx[2])))
        s = storlek * r.uniform(0.6, 1.4)
        i = len(verts)
        verts += [c + Vector((s, 0, -s * 0.5)), c + Vector((-s * 0.5, s * 0.87, -s * 0.5)),
                  c + Vector((-s * 0.5, -s * 0.87, -s * 0.5)), c + Vector((0, 0, s))]
        faces += [(i, i + 1, i + 2), (i, i + 1, i + 3), (i + 1, i + 2, i + 3), (i + 2, i, i + 3)]
    me = bpy.data.meshes.new(namn)
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(namn, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    return o


def _mat_klinker(F, a=(0.55, 0.52, 0.45), b=(0.12, 0.1, 0.08), skala=3.3):
    """Schackrutigt klinkergolv, nött och lite smutsigt."""
    m, nt, p = F._mat("klinker")
    v = F._koord(nt, 1.0)
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = skala
    ch.inputs["Color1"].default_value = (*a, 1)
    ch.inputs["Color2"].default_value = (*b, 1)
    nt.links.new(v, ch.inputs["Vector"])
    n = F._brus(nt, v, 1.2, 6)
    sm = F._ramp(nt, n.outputs["Fac"], [(0.3, (0.7, 0.7, 0.7)), (0.75, (1, 1, 1))])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1
    nt.links.new(ch.outputs["Color"], mul.inputs[6]); nt.links.new(sm.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], p.inputs["Base Color"])
    gr = F._ramp(nt, n.outputs["Fac"], [(0.3, (0.18,) * 3), (0.7, (0.45,) * 3)])
    nt.links.new(gr.outputs["Color"], p.inputs["Roughness"])
    return m


def _mat_imma(F, farg=(0.9, 0.92, 0.95), grovhet=0.35):
    """Immigt fönsterglas: grovt, med klarare strimmor där imman runnit."""
    m, nt, p = F._mat("imma")
    p.inputs["Base Color"].default_value = (*farg, 1)
    F._in(p, "Transmission Weight", "Transmission").default_value = 1.0
    p.inputs["IOR"].default_value = 1.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (30, 30, 1.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.0; n.inputs["Detail"].default_value = 4
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    r = F._ramp(nt, n.outputs["Fac"], [(0.35, (grovhet * 0.25,) * 3), (0.55, (grovhet,) * 3)])
    nt.links.new(r.outputs["Color"], p.inputs["Roughness"])
    return m


def _mat_rok(F, tathet=0.05, farg=(0.75, 0.72, 0.68), skala=2.0):
    m = bpy.data.materials.new("rok")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (*farg, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = skala; n.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Generated"], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value = 0.5; r.inputs["From Max"].default_value = 0.75
    r.inputs["To Min"].default_value = 0.0; r.inputs["To Max"].default_value = tathet
    nt.links.new(n.outputs["Fac"], r.inputs["Value"])
    # tunnare mot kanterna (sfärisk gradient)
    g = nt.nodes.new("ShaderNodeTexGradient"); g.gradient_type = "SPHERICAL"
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-1, -1, -1); mp.inputs["Scale"].default_value = (2, 2, 2)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], g.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(r.outputs["Result"], mul.inputs[0]); nt.links.new(g.outputs["Fac"], mul.inputs[1])
    nt.links.new(mul.outputs[0], v.inputs["Density"])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    return m


def _rok(F, namn, storlek, plats, tathet=0.05, farg=(0.75, 0.72, 0.68), skala=2.0):
    o = F.lada(namn, storlek, plats, avfasning=0)
    o.data.materials.append(_mat_rok(F, tathet, farg, skala))
    o["volym"] = True
    F.kartdold(o)
    return o


def _rundbord(F, namn, plats, duk, tra, radie=0.42):
    """Litet runt kafébord med vit duk som hänger ner."""
    g = F.grupp(namn)
    d = [F.cylinder(namn + "_fot", 0.2, 0.03, (0, 0, 0.015), tra, sidor=24),
         F.cylinder(namn + "_pelare", 0.035, 0.72, (0, 0, 0.37), tra, sidor=16),
         F.cylinder(namn + "_skiva", radie, 0.03, (0, 0, 0.735), tra, sidor=40)]
    dk = F.cylinder(namn + "_duk", radie + 0.02, 0.006, (0, 0, 0.753), duk, sidor=48)
    kant = F.cylinder(namn + "_dukkant", radie + 0.02, 0.24, (0, 0, 0.635), duk, radie2=radie + 0.02, sidor=48)
    # öppna kjolen: ta bort topp och botten genom att låta den vara tunn; vågor för veck
    w = kant.modifiers.new("veck", "WAVE"); w.use_normal = False; w.height = 0.0
    kant.scale = (1.0, 1.0, 1.0)
    bot = F.cylinder(namn + "_dukveck", radie + 0.06, 0.03, (0, 0, 0.52), duk, radie2=radie + 0.03, sidor=10)
    d += [dk, kant, bot]
    F.koppla(d, g)
    g.location = plats
    return g


def _kopp(F, namn, plats, porslin, kaffe=True):
    g = F.grupp(namn)
    d = [F.cylinder(namn + "_fat", 0.075, 0.01, (0, 0, 0.005), porslin, sidor=24, avfasning=0.003),
         F.cylinder(namn + "_kopp", 0.042, 0.065, (0, 0, 0.042), porslin, radie2=0.032, sidor=24)]
    d[1].rotation_euler = (math.pi, 0, 0)
    if kaffe:
        d.append(F.cylinder(namn + "_kaffe", 0.038, 0.004, (0, 0, 0.068), F.mat_enkel((0.04, 0.02, 0.01), 0.1), sidor=24))
    h = F.cylinder(namn + "_ora", 0.02, 0.006, (0.05, 0, 0.045), porslin, rot=(math.pi / 2, 0, 0), sidor=12)
    d.append(h)
    F.koppla(d, g)
    g.location = plats
    return g


def _glaskupa(F, namn, plats, glas, porslin, kaka):
    g = F.grupp(namn)
    d = [F.cylinder(namn + "_fat", 0.17, 0.02, (0, 0, 0.01), porslin, sidor=32, avfasning=0.004),
         F.cylinder(namn + "_fot", 0.04, 0.08, (0, 0, -0.04), porslin, radie2=0.07, sidor=24),
         F.cylinder(namn + "_kaka", 0.12, 0.08, (0, 0, 0.06), kaka, sidor=32, avfasning=0.01),
         F.cylinder(namn + "_glasyr", 0.122, 0.015, (0, 0, 0.105), F.mat_enkel((0.85, 0.8, 0.7), 0.4), sidor=32, avfasning=0.005)]
    ku = F.klot(namn + "_kupa", 0.16, (0, 0, 0.02), glas, skala=(1, 1, 1.25), delning=4)
    F.kartdold(ku)
    d.append(ku)
    d.append(F.klot(namn + "_knopp", 0.018, (0, 0, 0.225), glas))
    F.koppla(d, g)
    g.location = plats
    return g


def _pendel(F, namn, plats, energi=35, langd=0.9):
    """Taklampa med opalglaskupa (50-tal)."""
    g = F.grupp(namn)
    d = [F.cylinder(namn + "_stang", 0.008, langd, (0, 0, -langd / 2), F.mat_metall((0.55, 0.45, 0.28), 0.35), sidor=8),
         F.cylinder(namn + "_hals", 0.04, 0.06, (0, 0, -langd - 0.02), F.mat_metall((0.55, 0.45, 0.28), 0.35), sidor=16)]
    kupa = F.klot(namn + "_kupa", 0.17, (0, 0, -langd - 0.16), F.mat_ljus((1.0, 0.78, 0.5), 0.9), skala=(1, 1, 0.8), delning=4)
    d.append(kupa)
    d.append(F.ljus_punkt(namn + "_ljus", (0, 0, -langd - 0.2), energi, (1.0, 0.72, 0.42), 0.15))
    F.koppla(d, g)
    g.location = plats
    return g


# ---------------------------------------------------------------------------
#  kafe
# ---------------------------------------------------------------------------
def kafe(F):
    """Ett halvtomt 50-talskafé i Östberlin en snöig januarieftermiddag i skymningen."""
    B, D, H = 8.0, 10.0, 3.3
    x0, x1 = -B / 2, B / 2
    tapet = F.mat_tapet((0.50, 0.42, 0.25), (0.44, 0.36, 0.2), 7, 0.25)
    r = F.rum(B, D, H, _mat_klinker(F, (0.5, 0.47, 0.4), (0.16, 0.13, 0.1), 4.5), tapet, tak=F.mat_puts((0.6, 0.54, 0.42), 0.12, 1.0),
              listmat=F.mat_tra((0.16, 0.08, 0.035), 2, 0.4), utan=("fram",))
    trapanel = F.mat_tra((0.17, 0.085, 0.04), 2.5, 0.38)
    # bröstpanel i mörkt trä
    F.lada("panel_bak", (B, 0.04, 1.05), (0, D - 0.02, 0.525), trapanel, avfasning=0.004)
    F.lada("panel_bak_list", (B, 0.07, 0.05), (0, D - 0.04, 1.07), trapanel, avfasning=0.01)
    F.lada("panel_v", (0.04, D, 0.8), (x0 + 0.02, D / 2, 0.4), trapanel, avfasning=0.004)
    F.lada("panel_h", (0.04, D, 1.05), (x1 - 0.02, D / 2, 0.525), trapanel, avfasning=0.004)
    F.lada("taklist", (B, 0.12, 0.1), (0, D - 0.06, H - 0.05), F.mat_puts((0.6, 0.55, 0.43), 0.3), avfasning=0.01)

    # --- fönstren i vänster vägg (mot gatan) ---
    imma = _mat_imma(F)
    ram = F.mat_lack((0.2, 0.12, 0.06), 0.45)
    fz, fb, fh = 1.85, 1.9, 1.95
    for i, fy in enumerate((2.3, 5.0, 7.7)):
        F.hal(r["vagg_v"], (x0, fy, fz), (0.5, fb, fh))
        g = F.grupp(f"fonster{i}")
        t = 0.07
        delar = [F.lada(f"f{i}_ram_v", (0.12, t, fh), (0, -fb / 2 + t / 2, 0), ram),
                 F.lada(f"f{i}_ram_h", (0.12, t, fh), (0, fb / 2 - t / 2, 0), ram),
                 F.lada(f"f{i}_ram_o", (0.12, fb, t), (0, 0, fh / 2 - t / 2), ram),
                 F.lada(f"f{i}_ram_u", (0.12, fb, t), (0, 0, -fh / 2 + t / 2), ram),
                 F.lada(f"f{i}_tvar", (0.1, fb, 0.05), (0, 0, fh / 2 - 0.5), ram),
                 F.lada(f"f{i}_post", (0.1, 0.05, 0.5), (0, 0, fh / 2 - 0.25), ram)]
        gl = F.lada(f"f{i}_glas", (0.008, fb - 0.1, fh - 0.1), (0, 0, 0), imma, avfasning=0)
        F.kartdold(gl)
        delar.append(gl)
        # fönsterbräda och kaffegardin (halvhög spetsgardin på stång)
        delar.append(F.lada(f"f{i}_brada", (0.3, fb + 0.12, 0.04), (0.12, 0, -fh / 2 - 0.02), trapanel, avfasning=0.008))
        delar.append(F.cylinder(f"f{i}_stang", 0.008, fb, (0.08, 0, -fh / 2 + 0.75), F.mat_metall((0.6, 0.5, 0.3), 0.3), rot=(math.pi / 2, 0, 0)))
        gard = F.lada(f"f{i}_gardin", (0.02, fb - 0.1, 0.55), (0.08, 0, -fh / 2 + 0.47),
                      F.mat_tyg((0.85, 0.82, 0.72), 0.3, 400), avfasning=0.005)
        w = gard.modifiers.new("veck", "WAVE"); w.use_x = False; w.use_y = True; w.height = 0.015; w.width = 0.06; w.narrowness = 1.0
        gard.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1.0
        delar.append(gard)
        # snö i nederkanten utanpå glaset
        delar.append(F.lada(f"f{i}_snokant", (0.18, fb - 0.12, 0.06), (-0.12, 0, -fh / 2 + 0.07), F.mat_sno(), avfasning=0.03))
        F.koppla(delar, g)
        g.location = (x0, fy, fz)
        # dagsljus/skymning utifrån
        _osynlig(F.ljus_yta(f"skymning{i}", (x0 - 0.4, fy, fz + 0.3), (x0 + 3, fy, 0.6), (fb, fh), 45, (0.55, 0.65, 0.95)))
    # spegelvänd fönstertext (läses från gatan)
    guld = F.mat_metall((0.75, 0.58, 0.3), 0.35)
    F.text("fonstertext", "CAFÉ", (x0 + 0.01, 5.0, 2.45), 0.22, guld, rot=(math.pi / 2, 0, -math.pi / 2), djup=0.001)

    # --- utsikten: gatan, huset mittemot, gatlykta, snöfall ---
    sno = F.mat_sno()
    F.lada("gata_ute", (14, 30, 0.2), (x0 - 7, 5, -0.25), F.mat_gata((0.1, 0.1, 0.11), 0.3, sno=0.6), avfasning=0)
    F.lada("trottoar_ute", (2.5, 30, 0.2), (x0 - 1.3, 5, -0.05), sno, avfasning=0)
    puts_ute = F.mat_puts((0.32, 0.3, 0.28), 0.4, 1.0)
    F.lada("huset_mittemot", (1, 40, 16), (x0 - 13, 5, 7.5), puts_ute, avfasning=0)
    for i in range(8):
        for j in range(4):
            y = -6 + i * 3.0
            z = 1.6 + j * 3.4
            ljust = (i * 5 + j * 3) % 4 == 0
            F.lada("fonster_mittemot", (0.1, 1.1, 1.7), (x0 - 12.45, y, z),
                   F.mat_ljus((1, 0.72, 0.4), 1.6) if ljust else F.mat_enkel((0.03, 0.035, 0.04), 0.15), avfasning=0)
            F.lada("bleck_mittemot", (0.3, 1.3, 0.08), (x0 - 12.4, y, z - 0.9), sno, avfasning=0.02)
    F.lyktstolpe("gatlykta_ute", (x0 - 2.2, 6.2, -0.05), 4.0, 120)
    F.lada("trabant", (3.4, 1.5, 1.2), (x0 - 4.0, 3.2, 0.45), F.mat_lack((0.42, 0.45, 0.4), 0.35), avfasning=0.3)
    F.lada("trabant_tak", (3.4, 1.5, 0.12), (x0 - 4.0, 3.2, 1.08), sno, avfasning=0.05)
    F.dimma((14, 30, 16), (x0 - 7, 5, 7), 0.05, (0.6, 0.66, 0.8))
    _flingor("snofall", 1600, (x0 - 6, -4, 0), (x0 - 0.3, 14, 4.5), 0.012, F.mat_ljus((0.85, 0.88, 0.95), 1.2))
    F.varld((0.18, 0.22, 0.34), 0.35)

    # --- disken längs höger vägg ---
    dx = x1 - 1.7
    disk = F.grupp("disk_g")
    diskmat = F.mat_tra((0.2, 0.1, 0.045), 2, 0.3)
    marmor = F.mat_sten((0.55, 0.52, 0.46), 4, 0.25, 0.25)
    dd = [F.lada("disk_front", (0.08, 4.4, 1.0), (-0.3, 0, 0.5), diskmat, avfasning=0.01),
          F.lada("disk_kropp", (0.55, 4.4, 0.98), (0.0, 0, 0.49), diskmat, avfasning=0.01),
          F.lada("disk_skiva", (0.75, 4.5, 0.05), (0.0, 0, 1.025), marmor, avfasning=0.01),
          F.lada("disk_sockel", (0.06, 4.4, 0.12), (-0.33, 0, 0.06), F.mat_metall((0.6, 0.5, 0.3), 0.4), avfasning=0.005)]
    for k in range(5):
        dd.append(F.lada("disk_spegel", (0.03, 0.72, 0.62), (-0.35, -1.76 + k * 0.88, 0.52), diskmat, avfasning=0.02))
    F.koppla(dd, disk)
    disk.location = (dx, 7.3, 0)
    # samovaren / kaffemaskinen
    krom = F.mat_metall((0.82, 0.8, 0.76), 0.15)
    massing = F.mat_metall((0.75, 0.55, 0.28), 0.25)
    sv = F.grupp("samovar")
    sd = [F.cylinder("sam_fot", 0.2, 0.08, (0, 0, 0.04), massing, radie2=0.15, sidor=32),
          F.cylinder("sam_kropp", 0.2, 0.62, (0, 0, 0.39), krom, sidor=40, avfasning=0.02),
          F.klot("sam_kupol", 0.2, (0, 0, 0.7), krom, skala=(1, 1, 0.6), delning=4),
          F.cylinder("sam_topp", 0.04, 0.12, (0, 0, 0.86), massing, sidor=16),
          F.klot("sam_orn", 0.05, (0, 0, 0.95), massing),
          F.cylinder("sam_band", 0.205, 0.04, (0, 0, 0.55), massing, sidor=40),
          F.cylinder("sam_band2", 0.205, 0.04, (0, 0, 0.2), massing, sidor=40)]
    for a in (-0.5, 0.5):
        sd.append(F.cylinder("sam_kran", 0.018, 0.14, (-0.22 * math.cos(a), 0.22 * math.sin(a), 0.22), massing, rot=(0, math.pi / 2, -a)))
        sd.append(F.cylinder("sam_hand", 0.012, 0.06, (-0.29 * math.cos(a), 0.29 * math.sin(a), 0.26), F.mat_lack((0.03, 0.02, 0.02), 0.3)))
    F.koppla(sd, sv)
    sv.location = (dx + 0.05, 8.7, 1.05)
    # kaffeburkar och koppar på disken
    porslin = F.mat_lack((0.9, 0.88, 0.82), 0.15)
    for k in range(5):
        _kopp(F, "diskkopp", (dx - 0.05 + (k % 2) * 0.12, 8.1 + k * 0.1, 1.05), porslin, kaffe=False)
    glas = F.mat_glas((0.95, 0.97, 0.97), 0.03)
    kakor = [(0.45, 0.25, 0.12), (0.62, 0.48, 0.3), (0.3, 0.12, 0.08)]
    for k, ky in enumerate((5.85, 6.4, 6.95)):
        _glaskupa(F, "tartkupa", (dx - 0.05, ky, 1.13), glas, porslin, F.mat_enkel(kakor[k], 0.7))
    F.lada("kassaapparat", (0.35, 0.4, 0.3), (dx + 0.12, 7.55, 1.2), F.mat_metall((0.55, 0.45, 0.3), 0.35, 0.2), avfasning=0.03)
    F.lada("kassa_topp", (0.3, 0.3, 0.12), (dx + 0.2, 7.55, 1.41), F.mat_metall((0.55, 0.45, 0.3), 0.35), rot=(0, -0.4, 0), avfasning=0.02)
    F.yta(disk, "disk")
    for o in bpy.data.objects:
        if o.name.startswith(("tartkupa", "samovar", "sam_", "kassa", "diskkopp")) and o.parent is None:
            F.koppla(o, disk)
    F.yta(disk, "disk")

    # hyllor bakom disken med flaskor och koppar, spegel
    F.lada("spegel_disk", (0.03, 3.4, 1.0), (x1 - 0.03, 7.3, 1.9), F.mat_metall((0.7, 0.7, 0.68), 0.08), avfasning=0)
    F.lada("spegelram", (0.04, 3.5, 1.1), (x1 - 0.045, 7.3, 1.9), F.mat_tra((0.15, 0.07, 0.03), 2, 0.3), avfasning=0.01)
    hm = F.mat_tra((0.18, 0.09, 0.04), 2, 0.4)
    rng = random.Random(4)
    flaskfarg = [(0.1, 0.25, 0.08), (0.35, 0.15, 0.05), (0.08, 0.06, 0.04), (0.5, 0.45, 0.3)]
    for hz in (1.3, 2.55):
        F.lada("hylla_disk", (0.3, 3.6, 0.03), (x1 - 0.17, 7.3, hz), hm, avfasning=0.005)
        y = 5.65
        while y < 8.9:
            if hz > 2 and rng.random() < 0.55:
                F.cylinder("flaska", 0.035, 0.28, (x1 - 0.17, y, hz + 0.155), F.mat_glas(rng.choice(flaskfarg), 0.08), sidor=12)
                F.cylinder("flaskhals", 0.012, 0.08, (x1 - 0.17, y, hz + 0.33), F.mat_glas((0.1, 0.25, 0.08), 0.08), sidor=8)
            elif hz < 2:
                F.cylinder("hyllkopp", 0.04, 0.07, (x1 - 0.17, y, hz + 0.05), porslin, radie2=0.032, sidor=16)
            y += rng.uniform(0.11, 0.2)

    # radion på en vägghylla vid diskens ände
    rg = F.grupp("radio_g")
    bakelit = F.mat_lack((0.16, 0.08, 0.035), 0.3)
    rd = [F.lada("radio_lada", (0.26, 0.46, 0.3), (0, 0, 0.15), bakelit, avfasning=0.04),
          F.lada("radio_skala", (0.01, 0.32, 0.08), (-0.131, 0, 0.21), F.mat_ljus((1, 0.75, 0.4), 2.0), avfasning=0.004),
          F.lada("radio_tyg", (0.01, 0.34, 0.11), (-0.131, 0, 0.09), F.mat_tyg((0.4, 0.33, 0.2), 0.2, 400), avfasning=0.003)]
    for s in (-1, 1):
        rd.append(F.cylinder("radio_ratt", 0.022, 0.03, (-0.14, s * 0.12, 0.03), F.mat_lack((0.85, 0.8, 0.65), 0.3), rot=(0, math.pi / 2, 0)))
    F.koppla(rd, rg)
    rg.location = (dx + 0.02, 5.2, 1.05)
    rg.rotation_euler = (0, 0, -0.35)
    F.ljus_punkt("radioglod", (dx - 0.25, 5.1, 1.3), 0.8, (1, 0.7, 0.35), 0.05)

    # --- kyparen bakom disken ---
    kyp = F.figur("kypare", (dx - 0.62, 6.5, 0), rot_z=-1.05, hojd=1.74, rock=(0.82, 0.8, 0.74),
                  byxor=(0.02, 0.02, 0.025), hatt=False, har=(0.3, 0.29, 0.27), hud=(0.55, 0.38, 0.3),
                  rocklangd=0.55, krage=False, armar="ner", scarf=(0.02, 0.02, 0.02))
    F.yta(kyp, "kypare")

    # --- bakväggen: porträttet, menytavlan, dörren, klädhängaren ---
    pg = F.grupp("portratt_g")
    ramm = F.mat_metall((0.6, 0.45, 0.22), 0.4)
    pd = [F.lada("portratt_ram", (0.86, 0.06, 1.08), (0, 0, 0), ramm, avfasning=0.02)]
    bild = F.plan("portratt_bild", (0.68, 0.88), (0, -0.032, 0), F.mat_bild(TEX / "kafe_portratt.png", 0.35), rot=(math.pi / 2, 0, 0))
    pd.append(bild)
    F.koppla(pd, pg)
    pg.location = (0.4, D - 0.05, 2.25)
    F.yta(pg, "portratt")
    F.ljus_spot("portrattljus", (0.4, D - 0.7, H - 0.1), (0.4, D, 2.2), 25, (1, 0.8, 0.55), 45, 0.6)
    # menytavla
    F.lada("meny_ram", (0.66, 0.04, 0.86), (2.0, D - 0.03, 1.95), F.mat_tra((0.15, 0.07, 0.03), 2, 0.4), avfasning=0.01)
    F.plan("meny", (0.6, 0.8), (2.0, D - 0.055, 1.95), F.mat_bild(TEX / "kafe_meny.png", 0.7), rot=(math.pi / 2, 0, 0))
    # dörren ut till gatan (glasad, med filtdraperi)
    ddx = -2.55
    F.hal(r["vagg_bak"], (ddx, D, 1.12), (1.15, 0.5, 2.25))
    dg = F.grupp("dorr_g")
    karm = F.mat_tra((0.15, 0.075, 0.035), 2, 0.4)
    dorrd = [F.lada("dorr_karm_v", (0.08, 0.18, 2.3), (-0.56, 0, 1.15), karm),
             F.lada("dorr_karm_h", (0.08, 0.18, 2.3), (0.56, 0, 1.15), karm),
             F.lada("dorr_karm_o", (1.2, 0.18, 0.08), (0, 0, 2.26), karm),
             F.lada("dorr_blad_u", (1.04, 0.05, 0.95), (0, 0, 0.475), karm, avfasning=0.01),
             F.lada("dorr_blad_v", (0.12, 0.05, 1.3), (-0.46, 0, 1.6), karm),
             F.lada("dorr_blad_h", (0.12, 0.05, 1.3), (0.46, 0, 1.6), karm),
             F.lada("dorr_blad_o", (1.04, 0.05, 0.1), (0, 0, 2.2), karm),
             F.lada("dorr_skylt", (0.5, 0.01, 0.12), (0, -0.03, 1.02), F.mat_metall((0.7, 0.55, 0.28), 0.3), avfasning=0.003),
             F.cylinder("dorr_handtag", 0.015, 0.3, (0.38, -0.06, 1.05), F.mat_metall((0.7, 0.55, 0.28), 0.3))]
    dglas = F.lada("dorr_glas", (0.8, 0.01, 1.2), (0, 0, 1.55), _mat_imma(F, grovhet=0.5), avfasning=0)
    F.kartdold(dglas)
    dorrd.append(dglas)
    F.koppla(dorrd, dg)
    dg.location = (ddx, D - 0.02, 0)
    F.text("dorr_text", "AUSGANG", (ddx, D - 0.085, 1.02), 0.06, F.mat_enkel((0.05, 0.03, 0.02), 0.5), djup=0.001)
    # draperi på stång vid dörren (mot drag)
    F.cylinder("draperistang", 0.012, 1.8, (ddx + 0.3, D - 0.25, 2.45), F.mat_metall((0.6, 0.48, 0.28), 0.3), rot=(0, math.pi / 2, 0))
    drap = F.lada("draperi", (0.55, 0.06, 2.35), (ddx + 0.95, D - 0.25, 1.24), F.mat_tyg((0.16, 0.05, 0.04), 0.5), avfasning=0.03)
    w = drap.modifiers.new("veck", "WAVE"); w.use_x = True; w.use_y = False; w.height = 0.035; w.width = 0.13; w.narrowness = 1.2
    # utsikt genom dörren: gata och gatlykta
    F.lada("ute_bak", (6, 0.5, 6), (ddx, D + 4, 2.5), F.mat_puts((0.22, 0.24, 0.3), 0.3, 1.0), avfasning=0)
    F.lada("ute_bak_mark", (6, 4, 0.1), (ddx, D + 2, -0.05), sno, avfasning=0)
    _osynlig(F.ljus_yta("ute_dorr", (ddx, D + 1.5, 2.6), (ddx, D - 2, 0.5), (1.2, 1.2), 30, (0.55, 0.65, 0.95)))
    F.yta(dg, "utgang:ut")
    # klädhängare vid dörren med en hatt och en rock
    kh = F.grupp("kladhangare")
    kd = [F.cylinder("kh_stang", 0.022, 1.85, (0, 0, 0.925), F.mat_tra((0.13, 0.06, 0.03), 2, 0.4)),
          F.cylinder("kh_fot", 0.24, 0.03, (0, 0, 0.015), F.mat_lack((0.04, 0.03, 0.02), 0.4), sidor=24)]
    for i in range(4):
        a_ = i * math.pi / 2 + 0.4
        kd.append(F.cylinder("kh_krok", 0.01, 0.16, (0.07 * math.cos(a_), 0.07 * math.sin(a_), 1.76), F.mat_metall((0.6, 0.48, 0.28), 0.3), rot=(0, 0.9, a_)))
    kr = F.cylinder("kh_rock", 0.2, 1.05, (0.05, -0.12, 1.15), F.mat_tyg((0.2, 0.18, 0.15), 0.2), radie2=0.13, sidor=24)
    kr.scale = (1, 0.5, 1)
    kd.append(kr)
    kd.append(F.cylinder("kh_hatt", 0.15, 0.012, (-0.06, 0.05, 1.86), F.mat_tyg((0.12, 0.11, 0.1), 0.1)))
    kd.append(F.cylinder("kh_hattkulle", 0.085, 0.1, (-0.06, 0.05, 1.92), F.mat_tyg((0.12, 0.11, 0.1), 0.1), radie2=0.072))
    F.koppla(kd, kh)
    kh.location = (-1.55, D - 0.35, 0)
    # vägglampetter
    for lx in (-0.9, 1.25):
        F.lada("lampett_fot", (0.1, 0.06, 0.16), (lx, D - 0.03, 2.25), massing, avfasning=0.01)
        F.klot("lampett", 0.08, (lx, D - 0.14, 2.32), F.mat_ljus((1, 0.75, 0.45), 1.8), skala=(1, 1, 1.3))
        F.ljus_punkt("lampett_ljus", (lx, D - 0.25, 2.32), 12, (1, 0.72, 0.42), 0.08)
    for ly in (2.3, 5.0, 7.7):
        pass

    # --- borden ---
    duk = F.mat_tyg((0.86, 0.84, 0.78), 0.25, 300)
    tra = F.mat_tra((0.14, 0.07, 0.03), 2, 0.35)
    sits = F.mat_tyg((0.32, 0.12, 0.07), 0.35, 120)
    stoltra = F.mat_tra((0.15, 0.075, 0.03), 2, 0.35)

    def tung_stol(namn, plats, rot):
        s = F.stol(namn, plats, rot_z=rot, tra=stoltra, sits=sits)
        return s

    # hennes bord vid mittenfönstret
    by = 5.0
    bx = x0 + 0.62
    bord = _rundbord(F, "hennes_bord", (bx, by, 0), duk, tra)
    st1 = tung_stol("hennes_stol", (bx + 0.05, by + 0.62, 0), 0.1)
    st2 = tung_stol("tom_stol", (bx + 0.25, by - 0.6, 0), math.pi - 0.4)
    F.koppla([st1, st2], bord)
    vas = F.cylinder("vas", 0.025, 0.12, (bx - 0.2, by + 0.05, 0.82), F.mat_glas((0.8, 0.9, 0.85), 0.05), sidor=16)
    F.koppla([vas, F.cylinder("blomma", 0.004, 0.18, (bx - 0.2, by + 0.05, 0.92), F.mat_enkel((0.1, 0.2, 0.05), 0.6)),
              F.cylinder("askfat", 0.055, 0.02, (bx - 0.15, by - 0.22, 0.766), F.mat_glas((0.6, 0.65, 0.6), 0.1))], bord)
    F.yta(bord, "bordet")

    # Ilse (KESTREL)
    il = F.figur("ilse", (bx + 0.05, by + 0.62, 0), rot_z=0.1, hojd=1.68, rock=(0.06, 0.14, 0.09), sitter=True, kjol=True,
                 har=(0.07, 0.05, 0.035), harlangd=0.6, hatt=False, armar="fram", hud=(0.66, 0.48, 0.4),
                 huvudvridning=-0.75, axelbredd=0.88, scarf=(0.35, 0.3, 0.25))
    k = 1.68 / 1.78
    bokg = F.grupp("ilse_bok_g")
    bokm = F.mat_tyg((0.35, 0.08, 0.05), 0.2, 300)
    bd = [F.lada("ilse_bok_v", (0.13, 0.02, 0.19), (-0.065, 0, 0), bokm, rot=(0, 0, 0.35), avfasning=0.003),
          F.lada("ilse_bok_h", (0.13, 0.02, 0.19), (0.065, 0, 0), bokm, rot=(0, 0, -0.35), avfasning=0.003),
          F.lada("ilse_sidor", (0.24, 0.015, 0.18), (0, -0.012, 0.002), F.mat_papper((0.85, 0.82, 0.72)), avfasning=0.002)]
    F.koppla(bd, bokg)
    bokg.location = (0, -0.42 * k, 0.9 * k)
    bokg.rotation_euler = (-0.5, 0, 0)
    _lokalt(bokg, il)
    kopp = _kopp(F, "ilse_kopp", (bx + 0.12, by - 0.12, 0.756), porslin)
    F.yta(il, "ilse")
    F.yta(kopp, "ilse")
    F.lager([il, kopp], "ilse")

    # övriga bord
    for (tx, ty) in [(x0 + 0.62, 7.7), (-1.2, 3.4), (-0.9, 6.6), (0.9, 5.2), (-0.4, 8.6)]:
        b = _rundbord(F, "bord", (tx, ty, 0), duk, tra)
        rr = random.Random(int(tx * 10 + ty * 7))
        for a in (0.3, math.pi - 0.2):
            ang = a + rr.uniform(-0.4, 0.4)
            tung_stol("stol", (tx + 0.6 * math.sin(ang), ty + 0.6 * math.cos(ang), 0), ang + rr.uniform(-0.2, 0.2))
        if rr.random() < 0.6:
            _kopp(F, "kopp", (tx + rr.uniform(-0.15, 0.15), ty + rr.uniform(-0.15, 0.15), 0.756), porslin, kaffe=False)
        F.cylinder("askfat", 0.05, 0.02, (tx - 0.12, ty + 0.1, 0.766), F.mat_glas((0.6, 0.65, 0.6), 0.1))

    # en annan gäst längst in som läser tidning (ej klickbar)
    gx, gy = -0.4, 9.15
    gast = F.figur("gast", (gx, gy, 0), rot_z=0.15, hojd=1.75, rock=(0.18, 0.17, 0.15), sitter=True, hatt=True,
                   hattfarg=(0.14, 0.13, 0.12), armar="fram", har=(0.3, 0.28, 0.25))
    tg = F.grupp("gast_tidning")
    tp = F.mat_papper((0.72, 0.7, 0.62))
    F.koppla([F.lada("tidn_v", (0.3, 0.008, 0.45), (-0.15, 0, 0), tp, rot=(0, 0, 0.2), avfasning=0),
              F.lada("tidn_h", (0.3, 0.008, 0.45), (0.15, 0, 0), tp, rot=(0, 0, -0.2), avfasning=0),
              F.text("tidn_rubrik", "NEUES DEUTSCHLAND", (0.0, -0.035, 0.18), 0.035, F.mat_enkel((0.05, 0.05, 0.05), 0.8), djup=0.0003)], tg)
    tg.location = (0, -0.45 * 0.983, 0.98)
    tg.rotation_euler = (-0.15, 0, 0)
    _lokalt(tg, gast)

    # --- ljus: pendlar, rök i luften ---
    for (lx, ly) in [(x0 + 1.0, 5.0), (x0 + 1.0, 2.3), (x0 + 1.0, 7.7), (-0.6, 4.2), (-1.5, 7.2), (dx - 0.2, 8.6)]:
        _pendel(F, "pendel", (lx, ly, H), energi=30, langd=0.85)
    F.dimma((B, D, H), (0, D / 2, H / 2), 0.022, (0.85, 0.8, 0.72), anisotropi=0.45, brus=0.5)
    _rok(F, "rokslinga", (1.2, 1.2, 0.8), (bx + 0.2, by - 0.1, 2.3), 0.4, (0.8, 0.78, 0.75), 2.5)
    _rok(F, "roktak", (B, D, 0.8), (0, D / 2, H - 0.45), 0.12, (0.8, 0.76, 0.7), 1.2)
    _osynlig(F.ljus_yta("fyll", (0.5, 0.4, 2.8), (-1, 6, 1.0), (2, 2), 15, (1.0, 0.82, 0.6)))

    F.kamera((1.0, 1.2, 1.6), (-0.8, 7.0, 1.3), 22)
    F.exponering(0.45)
    return {"gradering": {"ton": (1.03, 1.0, 0.95), "mattnad": 0.8, "vinjett": 0.4}}

# ---------------------------------------------------------------------------
#  bron: Glienicke-bron i gryningen
# ---------------------------------------------------------------------------
def _bowler(F, namn, k, mat):
    """Plommonstop (bowler) i figurens lokala system (huvudets mitt i (0, -0.01k, 1.68k) för en stående figur)."""
    hc = Vector((0, -0.01 * k, 1.68 * k))
    d = []
    br = F.cylinder(namn + "_bratte", 0.155 * k, 0.012 * k, hc + Vector((0, 0, 0.07 * k)), mat, sidor=48)
    br.scale = (0.95, 1.12, 1.0)
    d.append(br)
    # uppvikta brättekanter på sidorna
    for s in (-1, 1):
        kk = F.cylinder(namn + "_kant", 0.02 * k, 0.2 * k, hc + Vector((s * 0.14 * k, 0, 0.082 * k)), mat, rot=(math.pi / 2, 0, 0), sidor=12)
        kk.scale = (1, 1, 1.0)
        d.append(kk)
    ku = F.klot(namn + "_kulle", 0.1 * k, hc + Vector((0, 0.005 * k, 0.08 * k)), mat, skala=(0.95, 1.1, 1.05), delning=4)
    d.append(ku)
    d.append(F.cylinder(namn + "_band", 0.098 * k, 0.025 * k, hc + Vector((0, 0.005 * k, 0.09 * k)), F.mat_tyg((0.01, 0.01, 0.01), 0.2), sidor=48))
    return d


def _bro_hojd(y, L):
    """Överramens höjd över brobanan längs bron (y från 0 till L), högst över pelarna."""
    pts = [(0, 3.2), (0.16, 8.0), (0.245, 10.5), (0.36, 7.0), (0.5, 5.0)]
    t = min(y, L - y) / L
    for (a, ha), (b, hb) in zip(pts, pts[1:]):
        if a <= t <= b:
            u = (t - a) / (b - a)
            u = (1 - math.cos(u * math.pi)) / 2
            return ha + (hb - ha) * u
    return pts[-1][1]


def bron(F):
    """Glienicke-bron i gryningsdimma. Utväxlingen: på andra sidan väntar svarta bilar med tända strålkastare."""
    L = 72.0            # brons längd (förkortad, dimman döljer resten)
    BX = 6.6            # fackverkens avstånd från mitten
    gron = F.mat_enkel((0.018, 0.1, 0.045), 0.55, namn="brogront")
    gron_rost = F.mat_metall((0.08, 0.15, 0.1), 0.6, 0.25)
    gron_rost.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.2
    sno = F.mat_sno()

    # --- fackverken ---
    bro = F.grupp("bron_g")
    delar = []
    for sx in (-1, 1):
        x = sx * BX
        balk = []
        steg = 4.5
        n = int(L / steg)
        for i in range(n):
            y0, y1 = i * steg, (i + 1) * steg
            h0, h1 = _bro_hojd(y0, L), _bro_hojd(y1, L)
            balk.append(((x, y0, 0.0), (x, y1, 0.0), 0.5, 0.9))           # underram
            balk.append(((x, y0, h0), (x, y1, h1), 0.55, 0.6))            # överram
            balk.append(((x, y0, 0.0), (x, y0, h0), 0.3, 0.35))           # vertikal
            if (i < n / 2) == (i % 2 == 0):
                balk.append(((x, y0, 0.2), (x, y1, h1 - 0.2), 0.22, 0.25))
            else:
                balk.append(((x, y1, 0.2), (x, y0, h0 - 0.2), 0.22, 0.25))
            # mellanstag (gitter)
            balk.append(((x, y0, h0 * 0.5), (x, y1, h1 * 0.5), 0.12, 0.15))
        balk.append(((x, L, 0.0), (x, L, _bro_hojd(L, L)), 0.3, 0.35))
        delar.append(_balkar(F, f"fackverk{sx}", balk, gron))
        # snö på underram och överram
        snobalk = [((x, i * steg, 0.47), (x, (i + 1) * steg, 0.47), 0.45, 0.06) for i in range(n)]
        snobalk += [((x, i * steg, _bro_hojd(i * steg, L) + 0.33), (x, (i + 1) * steg, _bro_hojd((i + 1) * steg, L) + 0.33), 0.42, 0.06) for i in range(n)]
        delar.append(_balkar(F, f"sno_fackverk{sx}", snobalk, sno))
    # tvärförband överst där fackverket är högt (tunnelkänsla)
    tvar = []
    steg = 4.5
    for i in range(int(L / steg) + 1):
        y = i * steg
        h = _bro_hojd(y, L)
        if h > 6.0:
            tvar.append(((-BX, y, h), (BX, y, h), 0.35, 0.4))
            if i % 2 == 0 and _bro_hojd(y + steg, L) > 6.0:
                h1 = _bro_hojd(y + steg, L)
                tvar.append(((-BX, y, h), (BX, y + steg, h1), 0.15, 0.15))
                tvar.append(((BX, y, h), (-BX, y + steg, h1), 0.15, 0.15))
    delar.append(_balkar(F, "tvarforband", tvar, gron))
    delar.append(_balkar(F, "sno_tvar", [((a[0][0], a[0][1], a[0][2] + 0.22), (a[1][0], a[1][1], a[1][2] + 0.22), 0.3, 0.05)
                                          for a in tvar if a[2] > 0.3], sno))

    # brobanan: körbana, trottoarer, kantsten, räcken
    gata = F.mat_gata((0.08, 0.08, 0.085), 0.4, kullersten=False, sno=0.4)
    delar.append(F.lada("korbana", (2 * BX - 1.2, L + 0.5, 0.3), (0, L / 2, -0.15), gata, avfasning=0))
    for sx in (-1, 1):
        delar.append(F.lada("trottoar", (2.2, L, 0.22), (sx * (BX + 0.6), L / 2, 0.11), F.mat_sten((0.4, 0.4, 0.4), 1.5), avfasning=0.02))
        delar.append(F.lada("trottoar_sno", (2.0, L, 0.05), (sx * (BX + 0.75), L / 2, 0.245), sno, avfasning=0.02))
        delar.append(F.lada("kantsten", (0.25, L, 0.18), (sx * (BX - 0.65), L / 2, 0.09), F.mat_sten((0.5, 0.5, 0.48), 2), avfasning=0.02))
        delar.append(F.lada("snovall", (0.7, L, 0.12), (sx * (BX - 1.0), L / 2, 0.05), sno, avfasning=0.05))
        # yttre räcke utanför trottoaren
        rx = sx * (BX + 1.7)
        rk = [((rx, 0, 1.05), (rx, L, 1.05), 0.08, 0.06), ((rx, 0, 0.55), (rx, L, 0.55), 0.04, 0.04)]
        for j in range(int(L / 1.5) + 1):
            rk.append(((rx, j * 1.5, 0.2), (rx, j * 1.5, 1.05), 0.04, 0.04))
        delar.append(_balkar(F, "racke", rk, gron))
        delar.append(_balkar(F, "racke_sno", [((rx, 0, 1.11), (rx, L, 1.11), 0.07, 0.05)], sno))
    # den vita gränslinjen mitt på bron
    linje = F.lada("granslinje", (2 * BX - 1.2, 0.5, 0.01), (0, L / 2, 0.006), F.mat_enkel((0.95, 0.95, 0.92), 0.6), avfasning=0)
    delar.append(linje)
    # skylt vid linjen (bara stolpe och tavla, texten syns inte i dimman)
    # brolyktor
    for y in (6, 22, 38, 54):
        for sx in (-1, 1):
            ly = F.lyktstolpe("brolykta", (sx * (BX + 1.4), y, 0.22), 4.2, 60, (1.0, 0.75, 0.45))
            delar.append(ly)
    F.koppla(delar, bro)
    F.yta(bro, "bron")

    # landfästen och stränder
    sten = F.mat_sten((0.36, 0.35, 0.33), 1.0, 0.9, 0.35)
    F.lada("landfaste", (2 * BX + 5, 4, 5), (0, -2, -2.5), sten, avfasning=0.05)
    F.lada("landfaste_bort", (2 * BX + 5, 4, 5), (0, L + 2, -2.5), sten, avfasning=0.05)
    mark = F.mat_gata((0.1, 0.1, 0.1), 0.2, sno=0.85)
    F.lada("strand", (140, 60, 4), (0, -33, -2.0), mark, avfasning=0)
    F.lada("strand_bort", (140, 60, 4), (0, L + 30, -2.0), mark, avfasning=0)
    F.lada("vag", (2 * BX - 1.2, 40, 0.3), (0, -20, -0.14), gata, avfasning=0)
    for sx in (-1, 1):
        F.lada("vagkant_sno", (3.0, 40, 0.3), (sx * (BX + 0.6), -20, 0.05), sno, avfasning=0.1)
    # vattnet med isflak
    F.plan("havel", (300, 300), (0, 60, -2.0), F.mat_enkel((0.008, 0.012, 0.016), 0.22))
    rr = random.Random(11)
    isflak = F.mat_sno((0.75, 0.78, 0.84))
    for _ in range(140):
        x = rr.choice((-1, 1)) * rr.uniform(BX + 3, 45)
        y = rr.uniform(-1, L + 10)
        s = rr.uniform(1.0, 5.0)
        F.lada("isflak", (s, s * rr.uniform(0.5, 1.2), 0.12), (x, y, -1.97), isflak, rot=(0, 0, rr.uniform(0, 3)), avfasning=0.05)
    # kala träd på stränderna (silhuetter i dimman)
    for i, (tx, ty) in enumerate([(-14, -12), (-22, -6), (-30, -15), (15, -14), (24, -8), (-16, L + 8), (18, L + 10), (-26, L + 14)]):
        F.tradgren("trad", (tx, ty, 0), 9 + (i % 3) * 2, 4, seed=i + 3)
    # vakttorn/byggnad svagt på bortre sidan
    F.lada("vakthus", (4, 3, 3), (-11, L + 6, 1.5), F.mat_puts((0.3, 0.3, 0.3)), avfasning=0.02)

    # --- bilarna på bortre sidan, strålkastare mot oss ---
    for i, (x, y) in enumerate([(-2.2, L / 2 + 9), (2.4, L / 2 + 11), (-0.2, L / 2 + 17)]):
        b = F.bil(f"ostbil{i}", (x, y, 0), rot_z=-math.pi / 2 + (0.05 if i else -0.04), farg=(0.03, 0.03, 0.035), lyktor=True)
        for c in F._med_barn(b):
            if c.type == "LIGHT":
                c.data.energy = 12000
                c.data.spot_size = math.radians(40)
    # figurer vid de bortre bilarna (silhuetter)
    F.figur("ostman1", (-0.8, L / 2 + 6.5, 0), rot_z=0.2, rock=(0.08, 0.08, 0.08), hattfarg=(0.06, 0.06, 0.06))
    F.figur("ostman2", (1.2, L / 2 + 7.5, 0), rot_z=-0.1, rock=(0.1, 0.1, 0.1), hattfarg=(0.06, 0.06, 0.06))

    # --- den här sidan: den svarta bilen och de tre männen ---
    bil = F.bil("rover", (3.3, 3.5, 0), rot_z=math.pi / 2 + 0.06, farg=(0.015, 0.015, 0.018), langd=4.5)
    F.lada("rover_sno_tak", (2.0, 1.3, 0.04), (3.3, 3.35, 1.4), sno, rot=(0, 0, math.pi / 2), avfasning=0.02)
    F.yta(bil, "bilen")

    k = 1.9 / 1.78
    vane = F.figur("vane", (-1.45, -4.6, 0), rot_z=math.pi - 0.55, hojd=1.9, rock=(0.025, 0.025, 0.03), hatt=False,
                   har=(0.1, 0.095, 0.09), handskar=True, scarf=(0.05, 0.05, 0.06), armar="ner", rocklangd=1.1)
    hm = F.mat_tyg((0.02, 0.02, 0.022), 0.15, 500)
    _lokalt(_bowler(F, "vane_bowler", k, hm), vane)
    # stängt paraply som käpp i höger hand
    pm = F.mat_tyg((0.015, 0.015, 0.017), 0.2)
    hand = Vector((0.29 * k, -0.06 * k, 0.83 * k))
    fot = Vector((0.36 * k, -0.3 * k, 0.0))
    mitt = (hand + fot) / 2
    rikt = hand - fot
    par = F.cylinder("vane_paraply", 0.03, rikt.length * 0.75, fot + rikt * 0.45, pm, radie2=0.012, sidor=16)
    par.rotation_euler = (-rikt).to_track_quat("Z", "Y").to_euler()
    spets = F.cylinder("vane_paraplyspets", 0.006, 0.12, fot + rikt * 0.04, F.mat_metall((0.6, 0.6, 0.6), 0.3), sidor=8)
    spets.rotation_euler = rikt.to_track_quat("Z", "Y").to_euler()
    skaft = F.cylinder("vane_skaft", 0.012, rikt.length * 0.2, fot + rikt * 0.92, F.mat_tra((0.12, 0.06, 0.03), 2, 0.3), sidor=8)
    skaft.rotation_euler = rikt.to_track_quat("Z", "Y").to_euler()
    _lokalt([par, spets, skaft], vane)
    F.yta(vane, "vane")

    fane = F.figur("fane", (1.75, -1.2, 0), rot_z=-math.pi / 2 - 0.35, hojd=1.8, rock=(0.45, 0.33, 0.2), hatt=False,
                   har=(0.62, 0.5, 0.3), scarf=(0.25, 0.08, 0.06), armar="fickor")
    kf = 1.8 / 1.78
    hc = Vector((0, -0.01 * kf, 1.68 * kf))
    cig = F.cylinder("fane_cigarett", 0.0045, 0.075, hc + Vector((0.012, -0.13 * kf, -0.05 * kf)), F.mat_papper((0.9, 0.88, 0.82)),
                     rot=(math.pi / 2 - 0.25, 0, 0), sidor=8)
    glod = F.klot("fane_glod", 0.006, hc + Vector((0.012, -0.168 * kf, -0.06 * kf)), F.mat_ljus((1.0, 0.35, 0.08), 40), delning=1)
    _lokalt([cig, glod], fane)
    F.yta(fane, "fane")
    _rok(F, "fane_rok", (0.6, 0.6, 0.9), (1.6, -1.25, 2.35), 0.6, (0.8, 0.82, 0.85), 3.0)

    stroud = F.figur("stroud", (-3.6, 1.2, 0), rot_z=0.45, hojd=1.76, rock=(0.3, 0.3, 0.3), hatt=True, hattfarg=(0.36, 0.36, 0.35),
                     har=(0.3, 0.27, 0.22), glasogon=True, armar="fickor", scarf=(0.12, 0.12, 0.14))
    F.yta(stroud, "stroud")

    # --- ljus och dimma ---
    F.varld((0.14, 0.17, 0.25), 0.5)
    F.ljus_sol("gryning", (0.25, -1.0, -0.2), 0.6, (1.0, 0.8, 0.62), 6)
    F.dimma((160, 200, 40), (0, 50, 14), 0.017, (0.55, 0.62, 0.76), anisotropi=0.6, brus=0.35)
    _osynlig(F.ljus_yta("fyll_framifran", (-3, -14, 4), (0, 0, 1.2), (6, 4), 70, (0.6, 0.7, 0.9)))

    F.kamera((-2.6, -9.5, 1.7), (0.6, 30, 2.8), 26)
    F.exponering(-0.1)
    return {"gradering": {"ton": (0.95, 1.0, 1.06), "mattnad": 0.92, "vinjett": 0.4}}

# ---------------------------------------------------------------------------
#  splash: ensam figur under gatlyktan, Muren i dimman
# ---------------------------------------------------------------------------
def _splash_scen(F):
    """En smal gata i Berlin om natten. Våt kullersten, en gatlykta, en man i trenchcoat sedd bakifrån,
    och längst bort Muren med taggtråd och ett vakttorn vars strålkastare sveper genom dimman."""
    W = 9.0              # gatans bredd mellan fasaderna
    gata = F.mat_gata((0.06, 0.06, 0.065), 0.92, kullersten=True)
    F.lada("gatan", (W - 3.6, 80, 0.2), (0, 30, -0.1), gata, avfasning=0)
    trottoar = F.mat_sten((0.26, 0.26, 0.26), 1.5, 0.35, 0.4)
    sno = F.mat_sno((0.6, 0.62, 0.66))
    puts = [F.mat_puts((0.25, 0.23, 0.21), 0.45, 1.0), F.mat_puts((0.3, 0.27, 0.23), 0.45, 1.0),
            F.mat_tegel((0.22, 0.13, 0.09), (0.3, 0.29, 0.27), 1.0, 0.6, 0.6)]
    morkt = F.mat_enkel((0.015, 0.017, 0.02), 0.15)
    rr = random.Random(21)
    for sx in (-1, 1):
        F.lada("trottoar", (1.8, 80, 0.15), (sx * (W / 2 - 0.9), 30, 0.075), trottoar, avfasning=0.02)
        F.lada("kantsten", (0.2, 80, 0.16), (sx * (W / 2 - 1.8), 30, 0.08), F.mat_sten((0.35, 0.35, 0.34), 2), avfasning=0.02)
        F.lada("ranna", (0.3, 80, 0.02), (sx * (W / 2 - 2.0), 30, 0.01), F.mat_enkel((0.02, 0.02, 0.022), 0.05), avfasning=0)
        y = -4.0
        i = 0
        while y < 30:
            bl = rr.uniform(9, 14)
            hojd = rr.uniform(14, 19)
            m = puts[i % 3]
            F.lada("fasad", (1.0, bl - 0.1, hojd), (sx * (W / 2 + 0.5), y + bl / 2, hojd / 2), m, avfasning=0)
            F.lada("takfot", (1.4, bl, 0.3), (sx * (W / 2 + 0.3), y + bl / 2, hojd), F.mat_sten((0.25, 0.25, 0.24)), avfasning=0.03)
            F.lada("sockel", (1.08, bl, 0.8), (sx * (W / 2 + 0.5), y + bl / 2, 0.4), F.mat_sten((0.2, 0.2, 0.2), 2), avfasning=0.02)
            for v in range(int(bl / 2.4)):
                fy = y + 1.4 + v * 2.4
                for vz in range(4):
                    z = 1.9 + vz * 3.4
                    if z > hojd - 2:
                        continue
                    ljust = rr.random() < 0.05
                    F.lada("fonster", (0.12, 1.1, 1.8), (sx * (W / 2 - 0.02), fy, z + 0.9),
                           F.mat_ljus((1, 0.68, 0.36), 0.35) if ljust else morkt, avfasning=0)
                    F.lada("fonsterbleck", (0.22, 1.25, 0.07), (sx * (W / 2 - 0.06), fy, z - 0.02), sno, avfasning=0.01)
            # en port
            F.lada("port", (0.15, 1.5, 2.6), (sx * (W / 2 - 0.02), y + bl - 1.2, 1.3), F.mat_tra((0.07, 0.04, 0.02), 2, 0.5), avfasning=0.01)
            y += bl
            i += 1
    # gatlyktan och mannen
    lx, ly = W / 2 - 1.45, 13.0
    lykta = F.lyktstolpe("lykta", (lx, ly, 0.15), 4.3, 320, (1.0, 0.7, 0.38))
    F.ljus_spot("lyktkagla", (lx, ly, 4.4), (lx - 0.6, ly + 0.4, 0), 1800, (1.0, 0.7, 0.4), 75, 0.9, 0.2)
    man = F.figur("mannen", (lx - 0.85, ly - 0.7, 0), rot_z=math.pi + 0.08, hojd=1.82, rock=(0.3, 0.26, 0.19),
                  hattfarg=(0.05, 0.05, 0.05), armar="fickor", rocklangd=1.15, har=(0.08, 0.06, 0.05))
    # bälte på trenchcoaten
    F.cylinder("balte", 0.172, 0.05, (lx - 0.85, ly - 0.7, 1.06), F.mat_tyg((0.24, 0.2, 0.14), 0.2), sidor=24).scale = (1.0, 0.75, 1.0)
    # avlägsna gatlyktor
    for y in (30.0,):
        F.lyktstolpe("lykta_bort", (-(W / 2 - 1.15), y, 0.15), 4.3, 120, (1.0, 0.72, 0.4))
    # parkerad bil i skuggan till vänster
    F.bil("bil", (-(W / 2 - 2.9), 19.0, 0), rot_z=math.pi / 2, farg=(0.03, 0.03, 0.035))
    # Muren tvärs över gatan
    betong = F.mat_sten((0.42, 0.41, 0.39), 1.0, 0.85, 0.35)
    my = 30.0
    for i in range(-10, 11):
        F.lada("murblock", (1.18, 0.5, 3.4), (i * 1.2, my, 1.7), betong, avfasning=0.02)
    F.cylinder("murkron", 0.3, 26, (0, my, 3.55), betong, rot=(0, math.pi / 2, 0), sidor=16)
    # taggtråd på vinklade stolpar
    jarn = F.mat_metall((0.12, 0.11, 0.1), 0.6, 0.3)
    tr = []
    for i in range(-12, 13):
        x = i * 1.0
        tr.append(((x, my, 3.4), (x, my - 0.3, 4.4), 0.04, 0.04))
    for j in range(4):
        z = 3.65 + j * 0.24
        yy = my - 0.08 - j * 0.07
        tr.append(((-13, yy, z), (13, yy, z + rr.uniform(-0.05, 0.05)), 0.012, 0.012))
    _balkar(F, "taggtrad", tr, jarn)
    # vakttorn bakom muren med strålkastare
    F.lada("torn_skaft", (1.6, 1.6, 9), (-4.5, my + 8, 4.5), betong, avfasning=0.03)
    F.lada("torn_hytt", (2.8, 2.8, 2.2), (-4.5, my + 8, 10.1), betong, avfasning=0.05)
    F.lada("torn_fonster", (2.85, 2.85, 0.6), (-4.5, my + 8, 10.3), F.mat_ljus((0.6, 0.65, 0.7), 0.4), avfasning=0.02)
    F.lada("torn_tak", (3.2, 3.2, 0.25), (-4.5, my + 8, 11.3), betong, avfasning=0.03)
    F.ljus_spot("stralkastare", (-4.5, my + 6.1, 10.6), (5, my - 12, 0), 40000, (0.75, 0.82, 1.0), 7, 0.4, 0.05)
    F.klot("stralkastare_glas", 0.2, (-4.5, my + 6.45, 10.6), F.mat_ljus((0.85, 0.9, 1.0), 40))
    # belysningen på dödsremsan bakom muren: muren och taggtråden blir silhuetter mot ljuset
    for x in (-9, -3, 3, 9):
        F.cylinder("remsstolpe", 0.08, 7, (x, my + 6, 3.5), betong, sidor=8)
        F.lada("remslampa", (0.6, 0.3, 0.2), (x, my + 5.8, 7.0), F.mat_ljus((0.85, 0.9, 1.0), 12), avfasning=0.02)
        F.ljus_spot("remsljus", (x, my + 5.6, 6.9), (x, my + 2, 0), 3000, (0.8, 0.88, 1.0), 80, 0.6, 0.2)
    # bakgrund
    F.lada("bortom", (80, 1, 30), (0, my + 30, 15), F.mat_puts((0.2, 0.2, 0.22), 0.3, 0.5), avfasning=0)
    F.varld((0.03, 0.04, 0.06), 1.0)
    F.dimma((40, 90, 30), (0, 30, 14), 0.045, (0.7, 0.75, 0.85), anisotropi=0.55, brus=0.4)
    return lx, ly


def splash(F):
    """Startbild 1280x800."""
    _splash_scen(F)
    F.kamera((-0.6, 0.0, 1.4), (0.9, 20, 4.2), 35)
    F.exponering(0.4)
    return {"gradering": {"ton": (0.93, 1.0, 1.08), "mattnad": 0.8, "vinjett": 0.55, "svart": 0.01}}


def splash_staende(F):
    """Startbild stående 800x1280."""
    _splash_scen(F)
    F.kamera((-0.2, 1.5, 1.4), (1.3, 20, 5.2), 30)
    F.exponering(0.4)
    return {"bredd": 800, "hojd": 1280,
            "gradering": {"ton": (0.93, 1.0, 1.08), "mattnad": 0.8, "vinjett": 0.55, "svart": 0.01}}


SCENER = {"kafe": kafe, "bron": bron, "splash": splash, "splash_staende": splash_staende}
