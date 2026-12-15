"""Scener: Departmentets entréhall (avdelningen) och arkivet i källaren (registret)."""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

HAR = Path(__file__).resolve().parent
TEX = HAR / "texturer"
FONT = "/usr/share/fonts/truetype/liberation/"


# ---------------------------------------------------------------------------
#  Texturer (ritas med PIL)
# ---------------------------------------------------------------------------
def _typsnitt(namn, storlek):
    from PIL import ImageFont
    try:
        return ImageFont.truetype(FONT + namn, storlek)
    except OSError:
        return ImageFont.load_default()


def _tex_klocka():
    """Urtavla som visar ca 10.40 (RGBA, rund)."""
    from PIL import Image, ImageDraw
    TEX.mkdir(parents=True, exist_ok=True)
    fil = TEX / "c_klocka.png"
    S = 512
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    d.ellipse((4, 4, S - 4, S - 4), fill=(226, 218, 196, 255))
    d.ellipse((30, 30, S - 30, S - 30), outline=(40, 34, 28, 255), width=3)
    f = _typsnitt("LiberationSerif-Regular.ttf", 46)
    rom = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    for i in range(60):
        a = math.radians(i * 6)
        r0 = c - 34 if i % 5 else c - 46
        d.line((c + math.sin(a) * r0, c - math.cos(a) * r0, c + math.sin(a) * (c - 30), c - math.cos(a) * (c - 30)),
               fill=(30, 26, 22, 255), width=5 if i % 5 == 0 else 2)
    for i, t in enumerate(rom):
        a = math.radians(i * 30)
        x, y = c + math.sin(a) * (c - 90), c - math.cos(a) * (c - 90)
        d.text((x, y), t, font=f, fill=(25, 22, 18, 255), anchor="mm")
    d.text((c, c + 95), "SMITH  LONDON", font=_typsnitt("LiberationSerif-Regular.ttf", 20), fill=(60, 50, 40, 255), anchor="mm")

    def visare(grader, langd, bredd):
        a = math.radians(grader)
        ex, ey = c + math.sin(a) * langd, c - math.cos(a) * langd
        bx, by = c - math.sin(a) * 30, c + math.cos(a) * 30
        d.line((bx, by, ex, ey), fill=(15, 13, 12, 255), width=bredd)
    visare((10 + 40 / 60) * 30, c * 0.5, 11)     # timvisaren
    visare(40 * 6, c * 0.78, 7)                   # minutvisaren
    d.ellipse((c - 12, c - 12, c + 12, c + 12), fill=(15, 13, 12, 255))
    # gulnad och smutsig
    rng = random.Random(4)
    for _ in range(300):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        if (x - c) ** 2 + (y - c) ** 2 < (c - 6) ** 2:
            d.point((x, y), fill=(150, 140, 110, 255))
    im.save(fil)
    return fil


def _tex_lapp(nr, rader, storlek=(300, 400), bakgrund=(222, 214, 190), typsnitt="LiberationMono-Regular.ttf",
              rubrik=None, fs=20):
    from PIL import Image, ImageDraw
    TEX.mkdir(parents=True, exist_ok=True)
    fil = TEX / f"c_lapp{nr}.png"
    im = Image.new("RGB", storlek, bakgrund)
    d = ImageDraw.Draw(im)
    y = 24
    if rubrik:
        fr = _typsnitt("LiberationSerif-Bold.ttf", int(fs * 1.7))
        d.text((storlek[0] / 2, y + fs), rubrik, font=fr, fill=(25, 22, 20), anchor="mm")
        y += int(fs * 3.2)
    f = _typsnitt(typsnitt, fs)
    for r in rader:
        d.text((22, y), r, font=f, fill=(35, 32, 30))
        y += int(fs * 1.35)
    rng = random.Random(nr)
    # fläckar, häftstift-hål, kant
    for _ in range(25):
        x, yy = rng.uniform(0, storlek[0]), rng.uniform(0, storlek[1])
        r = rng.uniform(2, 12)
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=tuple(int(v * rng.uniform(0.9, 0.97)) for v in bakgrund))
    d.rectangle((0, 0, storlek[0] - 1, storlek[1] - 1), outline=tuple(int(v * 0.8) for v in bakgrund), width=3)
    im.save(fil)
    return fil


def _tex_liggare():
    """Uppslagen in- och utlåningsliggare: två sidor med kolumner och handskrift."""
    from PIL import Image, ImageDraw
    TEX.mkdir(parents=True, exist_ok=True)
    fil = TEX / "c_liggare.png"
    W, H = 1024, 640
    im = Image.new("RGB", (W, H), (214, 204, 172))
    d = ImageDraw.Draw(im)
    rng = random.Random(11)
    fh = _typsnitt("LiberationSerif-Bold.ttf", 22)
    fs = _typsnitt("LiberationSans-Regular.ttf", 13)
    for sida in range(2):
        x0 = sida * W // 2
        d.text((x0 + W // 4, 30), "REGISTRY  -  FILES  ISSUED" if sida == 0 else "RETURNED / SIGNATURE", font=fh,
               fill=(70, 30, 25), anchor="mm")
        kol = [x0 + 30, x0 + 110, x0 + 260, x0 + 400, x0 + W // 2 - 20]
        for i, t in enumerate(["DATE", "FILE No.", "OFFICER", "ROOM"]):
            d.text((kol[i] + 4, 52), t, font=fs, fill=(90, 40, 35))
        for k in kol:
            d.line((k, 48, k, H - 30), fill=(160, 90, 80), width=2)
        for j in range(26):
            y = 70 + j * 21
            d.line((x0 + 30, y, x0 + W // 2 - 20, y), fill=(140, 150, 170), width=1)
            if j < 19 or sida == 0:
                for i in range(4):
                    xx = kol[i] + 6
                    n = rng.randint(3, 9)
                    for _ in range(n):
                        w = rng.randint(3, 9)
                        hh = rng.randint(-5, 2)
                        d.line((xx, y - 4, xx + w // 2, y - 8 + hh, xx + w, y - 4), fill=(30, 30, 60), width=2)
                        xx += w + rng.randint(0, 3)
    # rygg/skugga i mitten
    for i in range(40):
        v = int(214 - (40 - i) * 2.2)
        d.line((W // 2 - i, 0, W // 2 - i, H), fill=(v, int(v * 0.95), int(v * 0.8)))
        d.line((W // 2 + i, 0, W // 2 + i, H), fill=(v, int(v * 0.95), int(v * 0.8)))
    im.save(fil)
    return fil


# ---------------------------------------------------------------------------
#  Material
# ---------------------------------------------------------------------------
def _m(nt, op, a, b=None):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def mat_schack(F, ljus=(0.62, 0.6, 0.54), mork=(0.035, 0.035, 0.035), ruta=0.4, fog=(0.32, 0.31, 0.28)):
    """Schackrutigt stengolv (marmor), nött och smutsigt, med fogar."""
    m, nt, p = F._mat("schackgolv")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    xr = _m(nt, "DIVIDE", sep.outputs["X"], ruta)
    yr = _m(nt, "DIVIDE", sep.outputs["Y"], ruta)
    s = _m(nt, "ADD", _m(nt, "FLOOR", xr), _m(nt, "FLOOR", yr))
    mod = _m(nt, "FLOORED_MODULO", s, 2.0)
    gx = _m(nt, "ABSOLUTE", _m(nt, "SUBTRACT", _m(nt, "FRACT", xr), 0.5))
    gy = _m(nt, "ABSOLUTE", _m(nt, "SUBTRACT", _m(nt, "FRACT", yr), 0.5))
    kant = _m(nt, "GREATER_THAN", _m(nt, "MAXIMUM", gx, gy), 0.488)
    v = F._koord(nt, 1.0)
    marm = F._brus(nt, v, 2.5, 10, 0.7)
    marm.inputs["Distortion"].default_value = 2.0
    ad = F._ramp(nt, marm.outputs["Fac"], [(0.35, (0.82, 0.82, 0.8)), (0.5, (1, 1, 1)), (0.65, (0.88, 0.87, 0.85))])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(mod, mix.inputs["Factor"])
    mix.inputs[6].default_value = (*ljus, 1); mix.inputs[7].default_value = (*mork, 1)
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1
    nt.links.new(mix.outputs[2], mul.inputs[6]); nt.links.new(ad.outputs["Color"], mul.inputs[7])
    smuts = F._brus(nt, v, 0.4, 6, 0.6)
    sr = F._ramp(nt, smuts.outputs["Fac"], [(0.35, (0.72, 0.7, 0.66)), (0.7, (1, 1, 1))])
    mul2 = nt.nodes.new("ShaderNodeMix"); mul2.data_type = "RGBA"; mul2.blend_type = "MULTIPLY"; mul2.inputs["Factor"].default_value = 1
    nt.links.new(mul.outputs[2], mul2.inputs[6]); nt.links.new(sr.outputs["Color"], mul2.inputs[7])
    fm = nt.nodes.new("ShaderNodeMix"); fm.data_type = "RGBA"
    nt.links.new(kant, fm.inputs["Factor"])
    nt.links.new(mul2.outputs[2], fm.inputs[6]); fm.inputs[7].default_value = (*fog, 1)
    nt.links.new(fm.outputs[2], p.inputs["Base Color"])
    gr = F._ramp(nt, smuts.outputs["Fac"], [(0.3, (0.18,) * 3), (0.7, (0.55,) * 3)])
    grm = _m(nt, "MAXIMUM", gr.outputs["Color"], _m(nt, "MULTIPLY", kant, 0.9))
    nt.links.new(grm, p.inputs["Roughness"])
    inv = _m(nt, "SUBTRACT", 1.0, kant)
    F._bump(nt, p, inv, 0.3, 0.004)
    return m


def mat_kakel(F, farg=(0.06, 0.2, 0.12), bredd=0.15, hojd=0.075, fog=(0.5, 0.5, 0.46), smuts=0.3):
    """Glaserade kakelplattor (edvardianskt grönt), förband som tegel."""
    m, nt, p = F._mat("kakel")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sw = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sw.inputs[0])
    add = _m(nt, "ADD", sw.outputs["X"], sw.outputs["Y"])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add, cmb.inputs["X"]); nt.links.new(sw.outputs["Z"], cmb.inputs["Y"])
    b = nt.nodes.new("ShaderNodeTexBrick")
    b.inputs["Scale"].default_value = 1.0
    b.inputs["Mortar Size"].default_value = 0.003
    b.inputs["Mortar Smooth"].default_value = 0.3
    b.inputs["Brick Width"].default_value = bredd
    b.inputs["Row Height"].default_value = hojd
    b.inputs["Color1"].default_value = (*farg, 1)
    b.inputs["Color2"].default_value = (*F._morka(farg, 0.78), 1)
    b.inputs["Mortar"].default_value = (*fog, 1)
    nt.links.new(cmb.outputs[0], b.inputs["Vector"])
    v = F._koord(nt, 1.0)
    n = F._brus(nt, v, 1.5, 6)
    sr = F._ramp(nt, n.outputs["Fac"], [(0.3, (1 - smuts,) * 3), (0.75, (1, 1, 1))])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1
    nt.links.new(b.outputs["Color"], mul.inputs[6]); nt.links.new(sr.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], p.inputs["Base Color"])
    rough = _m(nt, "ADD", _m(nt, "MULTIPLY", b.outputs["Fac"], 0.7), 0.12)
    nt.links.new(rough, p.inputs["Roughness"])
    F._in(p, "Coat Weight", "Clearcoat").default_value = 0.3
    inv = _m(nt, "SUBTRACT", 1.0, b.outputs["Fac"])
    F._bump(nt, p, inv, 0.4, 0.003)
    return m


def mat_bild_alfa(F, fil, grovhet=0.6):
    m, nt, p = F._mat("bildalfa")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(fil))
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = grovhet
    return m


def mat_nat(F, farg=(0.25, 0.25, 0.24), ruta=0.05, trad=0.08):
    """Nätgaller (rutmönster, genomskinligt mellan trådarna)."""
    m, nt, p = F._mat("nat")
    p.inputs["Base Color"].default_value = (*farg, 1)
    p.inputs["Metallic"].default_value = 0.8
    p.inputs["Roughness"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    # diagonalt nät i väggens plan: använd (x+y) och z
    u = _m(nt, "ADD", sep.outputs["X"], sep.outputs["Y"])
    a = _m(nt, "DIVIDE", _m(nt, "ADD", u, sep.outputs["Z"]), ruta)
    b = _m(nt, "DIVIDE", _m(nt, "SUBTRACT", u, sep.outputs["Z"]), ruta)
    ga = _m(nt, "LESS_THAN", _m(nt, "ABSOLUTE", _m(nt, "SUBTRACT", _m(nt, "FRACT", a), 0.5)), trad)
    gb = _m(nt, "LESS_THAN", _m(nt, "ABSOLUTE", _m(nt, "SUBTRACT", _m(nt, "FRACT", b), 0.5)), trad)
    nt.links.new(_m(nt, "MAXIMUM", ga, gb), p.inputs["Alpha"])
    return m


def oppna_botten(o):
    """Tar bort nedåtvända lock (bottenytan) på en kon/cylinder så att ljuset kan lysa ut ur skärmen."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bort = [f for f in bm.faces if f.normal.z < -0.9]
    bmesh.ops.delete(bm, geom=bort, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    return o


def _glas(F, o):
    """Glas skuggar inte (så att dagsljuset kommer in) och skymmer inte klickkartan."""
    for x in F._med_barn(o):
        if hasattr(x, "visible_shadow"):
            x.visible_shadow = False
        F.kartdold(x)
    return o


# ---------------------------------------------------------------------------
#  Byggdelar
# ---------------------------------------------------------------------------
def saxgaller(F, namn, bredd=1.2, hojd=2.2, mat=None, steg=0.15, nivaer=4):
    """Hissgaller (saxgaller) i XZ-planet, underkantens mitt i origo, framsidan mot -Y."""
    mat = mat or F.mat_metall((0.78, 0.58, 0.3), 0.3)
    d = []
    n = max(2, round(bredd / steg))
    s = bredd / n
    t = 0.014
    for i in range(n + 1):
        x = -bredd / 2 + i * s
        d.append(F.lada(namn + "_lodrat", (0.012, 0.02, hojd - 0.1), (x, 0, hojd / 2), mat, avfasning=0))
    zh = (hojd - 0.2) / nivaer
    L = math.hypot(s, zh)
    a = math.atan2(zh, s)
    for j in range(nivaer):
        z = 0.1 + j * zh + zh / 2
        for i in range(n):
            x = -bredd / 2 + i * s + s / 2
            d.append(F.lada(namn + "_diag", (L, 0.008, t), (x, -0.012, z), mat, rot=(0, -a, 0), avfasning=0))
            d.append(F.lada(namn + "_diag", (L, 0.008, t), (x, 0.012, z), mat, rot=(0, a, 0), avfasning=0))
    for z in (0.05, hojd - 0.04):
        d.append(F.lada(namn + "_skena", (bredd + 0.04, 0.05, 0.05), (0, 0, z), mat, avfasning=0.005))
    d.append(F.lada(namn + "_grepp", (0.03, 0.06, 0.3), (bredd / 2 - 0.05, -0.04, 1.05), mat, avfasning=0.008))
    g = F.grupp(namn)
    F.koppla(d, g)
    return g


def placera(g, plats, rot_z=0.0):
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def boasering(F, namn, langd, tra, kakel=None, z_kakel=1.25, z_topp=2.9, faltbredd=0.6):
    """Väggbeklädnad i lokala koordinater: X = 0..langd längs väggen, framsidan mot -Y.
    Kakel nedtill (om kakel ges), ekboasering med fyllningar ovanför, list överst."""
    d = []
    z0 = 0.0
    if kakel is not None:
        d.append(F.lada(namn + "_kakel", (langd, 0.02, z_kakel), (langd / 2, -0.01, z_kakel / 2), kakel, avfasning=0))
        d.append(F.lada(namn + "_kakellist", (langd, 0.045, 0.06), (langd / 2, -0.022, z_kakel), kakel, avfasning=0.012))
        d.append(F.lada(namn + "_sockel", (langd, 0.03, 0.16), (langd / 2, -0.03, 0.08), F.mat_lack((0.03, 0.06, 0.04), 0.25), avfasning=0.008))
        z0 = z_kakel + 0.03
    h = z_topp - z0
    d.append(F.lada(namn + "_skiva", (langd, 0.02, h), (langd / 2, -0.01, z0 + h / 2), tra, avfasning=0))
    rail = 0.11
    for z in (z0 + rail / 2, z_topp - rail / 2):
        d.append(F.lada(namn + "_regel", (langd, 0.035, rail), (langd / 2, -0.03, z), tra, avfasning=0.006))
    n = max(1, round(langd / faltbredd))
    fb = langd / n
    for i in range(n + 1):
        d.append(F.lada(namn + "_stil", (0.09, 0.035, h), (i * fb, -0.03, z0 + h / 2), tra, avfasning=0.006))
    for i in range(n):
        d.append(F.lada(namn + "_fyllning", (fb - 0.17, 0.03, h - 2 * rail - 0.08), (i * fb + fb / 2, -0.025, z0 + h / 2), tra,
                        avfasning=0.018))
    d.append(F.lada(namn + "_krona", (langd, 0.07, 0.07), (langd / 2, -0.04, z_topp + 0.03), tra, avfasning=0.02))
    g = F.grupp(namn)
    F.koppla(d, g)
    return g


def telefon(F, namn):
    """Svart bakelittelefon (lokala koordinater, framsidan mot -Y)."""
    bak = F.mat_lack((0.012, 0.012, 0.013), 0.22)
    d = [F.lada(namn + "_fot", (0.17, 0.22, 0.06), (0, 0, 0.03), bak, avfasning=0.02),
         F.lada(namn + "_kropp", (0.15, 0.16, 0.07), (0, 0.01, 0.08), bak, rot=(-0.3, 0, 0), avfasning=0.03),
         F.cylinder(namn + "_nummerskiva", 0.045, 0.012, (0, -0.06, 0.1), F.mat_lack((0.75, 0.72, 0.65), 0.3), rot=(-1.0, 0, 0)),
         F.cylinder(namn + "_lur", 0.017, 0.2, (0, 0.03, 0.15), bak, rot=(0, math.pi / 2, 0), avfasning=0.005)]
    for s in (-1, 1):
        d.append(F.lada(namn + "_lurande", (0.05, 0.06, 0.04), (s * 0.1, 0.03, 0.135), bak, avfasning=0.015))
    d.append(F.cylinder(namn + "_sladd", 0.004, 0.4, (0.05, 0.25, 0.01), bak, rot=(math.pi / 2, 0, 0.3)))
    g = F.grupp(namn)
    F.koppla(d, g)
    return g


def taxi(F, namn, plats, rot_z=0.0):
    """Svart London-taxi: en rundad bil med gul TAXI-skylt på taket."""
    g = F.bil(namn, plats, rot_z, farg=(0.012, 0.012, 0.014), langd=4.3)
    sk = F.grupp(namn + "_skyltgrupp")
    gul = F.mat_ljus((1.0, 0.72, 0.15), 6.0)
    svart = F.mat_enkel((0.02, 0.02, 0.02), 0.5)
    d = [F.lada(namn + "_skylt", (0.18, 0.4, 0.13), (0.6, 0, 1.44), gul, avfasning=0.02),
         F.lada(namn + "_skyltfot", (0.22, 0.44, 0.03), (0.6, 0, 1.37), svart, avfasning=0.01)]
    for sy, rz in ((-1, 0.0), (1, math.pi)):
        d.append(F.text(namn + "_taxitext", "TAXI", (0.6, sy * 0.205, 1.44), 0.075, svart, rot=(math.pi / 2, 0, rz), djup=0.002))
    sno = F.mat_sno()
    d.append(F.lada(namn + "_sno_tak", (1.5, 1.0, 0.04), (-0.35, 0, 1.385), sno, avfasning=0.02))
    d.append(F.lada(namn + "_sno_huv", (0.9, 1.2, 0.03), (1.6, 0, 0.94), sno, avfasning=0.015))
    F.koppla(d, sk)
    sk.parent = g
    sk.matrix_parent_inverse.identity()
    return g


def stalhylla(F, namn, langd=2.0, hojd=2.1, djup=0.45, hyllor=6, mat=None, mappar=None, seed=0, fyllnad=0.9):
    """Grå stålhylla full av arkivmappar och kartonger. Lokala koordinater, X längs hyllan, framsidan mot -Y.
    mappar = lista av material för mappar/kartonger."""
    r = random.Random(seed)
    mat = mat or F.mat_lack((0.36, 0.37, 0.36), 0.5)
    d = []
    for x in (0, langd):
        for y in (-djup / 2, djup / 2):
            d.append(F.lada(namn + "_stolpe", (0.035, 0.035, hojd), (x, y, hojd / 2), mat, avfasning=0))
    fack = (hojd - 0.1) / hyllor
    for i in range(hyllor + 1):
        z = 0.08 + i * fack
        d.append(F.lada(namn + "_plan", (langd, djup, 0.02), (langd / 2, 0, z), mat, avfasning=0.003))
        if i == hyllor:
            break
        x = 0.03
        while x < langd - 0.05:
            if r.random() > fyllnad:
                x += r.uniform(0.05, 0.2)
                continue
            m = r.choice(mappar)
            if r.random() < 0.15:
                # kartong
                w = r.uniform(0.25, 0.4)
                hh = min(fack - 0.05, r.uniform(0.22, 0.3))
                if x + w > langd - 0.02:
                    break
                d.append(F.lada(namn + "_kartong", (w, djup - 0.06, hh), (x + w / 2, r.uniform(-0.02, 0.02), z + 0.01 + hh / 2), m,
                                rot=(0, 0, r.uniform(-0.03, 0.03)), avfasning=0.006))
                if r.random() < 0.6:
                    d.append(F.lada(namn + "_etikett", (0.09, 0.004, 0.05), (x + w / 2, -djup / 2 + 0.025, z + 0.01 + hh * 0.6),
                                    mappar[0], avfasning=0))
                x += w + 0.01
            else:
                # bunt stående mappar
                w = r.uniform(0.12, 0.35)
                hh = min(fack - 0.05, r.uniform(0.24, 0.32))
                if x + w > langd - 0.02:
                    break
                lut = r.uniform(-0.12, 0.12) if r.random() < 0.3 else 0.0
                d.append(F.lada(namn + "_bunt", (w, djup - 0.08, hh), (x + w / 2, r.uniform(-0.02, 0.03), z + 0.01 + hh / 2), m,
                                rot=(0, lut, 0), avfasning=0.004))
                # liggande mappar ovanpå ibland
                if r.random() < 0.25:
                    d.append(F.lada(namn + "_liggande", (0.24, 0.32, r.uniform(0.02, 0.06)), (x + w / 2, 0, z + 0.02 + hh + 0.03),
                                    r.choice(mappar), rot=(0, 0, r.uniform(-0.2, 0.2)), avfasning=0.003))
                x += w + r.uniform(0.0, 0.02)
    g = F.grupp(namn)
    F.koppla(d, g)
    return g


def _valv(F, namn, bredd, langd, z_fot, pil, mat, y0=0.0, n=24, tjocklek=0.25):
    """Tunnvalv (segmentbåge) över x = ±bredd/2, längs Y från y0 till y0+langd. Undersidan vänd nedåt."""
    R = ((bredd / 2) ** 2 + pil ** 2) / (2 * pil)
    zc = z_fot + pil - R
    verts, faces = [], []
    for j, y in enumerate((y0, y0 + langd)):
        for i in range(n + 1):
            x = -bredd / 2 + bredd * i / n
            z = zc + math.sqrt(R * R - x * x)
            verts.append((x, y, z))
    for i in range(n):
        a, b = i, i + 1
        c, d = n + 1 + i + 1, n + 1 + i
        faces.append((a, d, c, b))
    me = bpy.data.meshes.new(namn)
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(namn, me)
    F._lank(o)
    for pol in me.polygons:
        pol.use_smooth = True
    s = o.modifiers.new("tjocklek", "SOLIDIFY")
    s.thickness = tjocklek
    s.offset = 1.0
    me.materials.append(mat)
    return o


# ---------------------------------------------------------------------------
#  Scen 1: entréhallen
# ---------------------------------------------------------------------------
def avdelningen(F):
    """Departmentets entréhall i London, en vinterförmiddag (ca 10.40). Dagsljus genom entrén, taxi utanför."""
    B, D, H = 8.0, 11.0, 5.0
    puts = F.mat_puts((0.56, 0.53, 0.45), 0.35, 2.0)
    r = F.rum(B, D, H, mat_schack(F), puts, tak=F.mat_puts((0.5, 0.48, 0.42), 0.3, 1.5), lister=False)
    ek = F.mat_tra((0.11, 0.06, 0.03), 2.0, 0.42)
    kakel = mat_kakel(F)
    mahogny = F.mat_tra((0.16, 0.05, 0.025), 1.8, 0.3)
    mass = F.mat_metall((0.72, 0.53, 0.27), 0.28)
    svart = F.mat_lack((0.02, 0.02, 0.02), 0.3)

    # --- entrén i bakväggen: dubbeldörrar med glas och ett frostat överljus ---
    ex, eb, eh = 1.6, 2.6, 3.95
    F.hal(r["vagg_bak"], (ex, D, eh / 2), (eb, 0.5, eh))
    klart = F.mat_glas((0.85, 0.9, 0.92), 0.02, smuts=0.03)
    frost = F.mat_glas((0.92, 0.94, 0.95), 0.45)
    dorrtra = F.mat_tra((0.09, 0.05, 0.025), 1.8, 0.35)
    ent = []
    k = 0.12
    ent += [F.lada("ent_karm_v", (k, 0.3, eh), (ex - eb / 2 + k / 2, D, eh / 2), dorrtra),
            F.lada("ent_karm_h", (k, 0.3, eh), (ex + eb / 2 - k / 2, D, eh / 2), dorrtra),
            F.lada("ent_karm_o", (eb, 0.3, k), (ex, D, eh - k / 2), dorrtra),
            F.lada("ent_kampare", (eb, 0.3, 0.14), (ex, D, 3.0), dorrtra)]
    bladb = (eb - 2 * k) / 2
    for s in (-1, 1):
        cx = ex + s * bladb / 2
        ent += [F.lada("ent_blad_sida", (0.09, 0.06, 2.93), (cx - bladb / 2 + 0.045, D - 0.02, 1.465), dorrtra),
                F.lada("ent_blad_sida", (0.09, 0.06, 2.93), (cx + bladb / 2 - 0.045, D - 0.02, 1.465), dorrtra),
                F.lada("ent_blad_nere", (bladb, 0.06, 0.85), (cx, D - 0.02, 0.425), dorrtra, avfasning=0.01),
                F.lada("ent_spegel", (bladb - 0.25, 0.08, 0.55), (cx, D - 0.02, 0.43), dorrtra, avfasning=0.02),
                F.lada("ent_blad_uppe", (bladb, 0.06, 0.12), (cx, D - 0.02, 2.87), dorrtra),
                F.lada("ent_sparkplat", (bladb - 0.04, 0.07, 0.2), (cx, D - 0.025, 0.12), mass, avfasning=0.003),
                F.cylinder("ent_handtag", 0.016, 0.5, (cx - s * (bladb / 2 - 0.13), D - 0.08, 1.15), mass)]
        g = F.lada("ent_glas", (bladb - 0.16, 0.008, 1.95), (cx, D - 0.02, 1.83), klart, avfasning=0)
        _glas(F, g)
    for i in range(1, 5):
        ent.append(F.lada("ent_overljus_sprojs", (0.03, 0.06, 0.8), (ex - eb / 2 + k + i * (eb - 2 * k) / 5, D, 3.45), dorrtra))
    _glas(F, F.lada("ent_overljus", (eb - 2 * k, 0.01, 0.82), (ex, D, 3.48), frost, avfasning=0))
    # mässingsbokstäver i överljuset? Nej – Departmentet skyltar inte. Bara gatunumret.
    F.text("ent_nummer", "54", (ex, D - 0.04, 3.48), 0.32, F.mat_metall((0.6, 0.45, 0.2), 0.3), rot=(math.pi / 2, 0, 0), djup=0.01)
    # dörrmatta
    F.lada("dorrmatta", (2.0, 1.1, 0.02), (ex, D - 0.75, 0.01), F.mat_tyg((0.12, 0.1, 0.08), 0.1, 60), avfasning=0.005)

    # högt frostat fönster till vänster om entrén
    wx, wz, wb, wh = -1.2, 3.2, 1.3, 2.2
    F.hal(r["vagg_bak"], (wx, D, wz), (wb, 0.5, wh))
    fon = F.fonster("fonster_hogt", (wx, D, wz), wb, wh, ram=F.mat_lack((0.5, 0.48, 0.42), 0.5), glas=frost, sprojs=(2, 3))
    _glas(F, [c for c in fon.children if c.name.endswith("_glas")][0])

    # --- väggbeklädnad: kakel nedtill, ekboasering ovanför ---
    vb = boasering(F, "boas_v", D, ek, kakel)                     # vänster vägg
    placera(vb, (-B / 2, 0, 0), math.pi / 2)
    hy0, hy1 = 4.95, 6.35                                          # hissöppningen i höger vägg
    placera(boasering(F, "boas_h1", D - hy1, ek, kakel), (B / 2, D, 0), -math.pi / 2)
    placera(boasering(F, "boas_h2", hy0, ek, kakel), (B / 2, hy0, 0), -math.pi / 2)
    placera(boasering(F, "boas_b1", ex - eb / 2 + B / 2 - 0.05, ek, kakel, z_topp=2.0), (-B / 2, D, 0))
    placera(boasering(F, "boas_b2", B / 2 - (ex + eb / 2) - 0.05, ek, kakel, z_topp=2.9), (ex + eb / 2 + 0.05, D, 0))
    # taklist
    for (sz, pl) in [((B, 0.12, 0.18), (0, D - 0.06, H - 0.09)), ((0.12, D, 0.18), (-B / 2 + 0.06, D / 2, H - 0.09)),
                     ((0.12, D, 0.18), (B / 2 - 0.06, D / 2, H - 0.09))]:
        F.lada("taklist", sz, pl, F.mat_puts((0.6, 0.58, 0.5), 0.3), avfasning=0.03)

    # --- utsidan: trottoar, gata med snö, taxi, husen mittemot i dimma ---
    sno = F.mat_sno()
    F.lada("trottoar", (30, 3.5, 0.15), (ex, D + 1.9, -0.075), F.mat_gata((0.3, 0.3, 0.3), 0.3, sno=0.6), avfasning=0)
    F.lada("trottoarkant", (30, 0.3, 0.2), (ex, D + 3.7, -0.1), F.mat_sten((0.4, 0.4, 0.38)), avfasning=0.02)
    F.lada("gatan", (30, 10, 0.2), (ex, D + 8.7, -0.25), F.mat_gata((0.08, 0.08, 0.085), 0.7, sno=0.4), avfasning=0)
    F.lada("trappsteg", (eb + 0.6, 0.5, 0.12), (ex, D + 0.4, -0.02), F.mat_sten((0.5, 0.49, 0.46)), avfasning=0.02)
    tx = taxi(F, "taxi", (ex + 0.2, D + 4.8, 0), math.pi)
    F.yta(tx, "taxi")
    fasad = F.mat_sten((0.5, 0.48, 0.44), 1.0, 0.85, 0.35)
    F.lada("fasad_mittemot", (40, 1, 18), (ex, D + 15, 9), fasad, avfasning=0)
    fm = F.mat_enkel((0.03, 0.035, 0.04), 0.15)
    for i in range(9):
        for j in range(3):
            x = ex - 10 + i * 2.5
            z = 1.4 + j * 3.4
            lys = (i * 5 + j) % 7 == 3
            F.lada("fonster_mittemot", (1.1, 0.1, 2.0), (x, D + 14.45, z), F.mat_ljus((1, 0.78, 0.5), 1.5) if lys else fm, avfasning=0)
            F.lada("bleck_mittemot", (1.3, 0.3, 0.06), (x, D + 14.4, z - 1.05), sno, avfasning=0.01)
    for i in range(30):
        F.cylinder("staket", 0.012, 1.0, (ex - 9 + i * 0.6, D + 13.8, 0.5), svart, sidor=6)
    F.lada("staket_rack", (18, 0.03, 0.04), (ex, D + 13.8, 1.0), svart, avfasning=0)
    F.lyktstolpe("lykta_ute", (ex - 2.6, D + 3.3, 0), energi=0)
    # tunn dimma fram till taxin, tätare bortom (husen mittemot bara anas)
    F.dimma((40, 6.2, 14), (ex, D + 3.4, 6), 0.012, (0.7, 0.73, 0.78))
    F.dimma((40, 14, 18), (ex, D + 13.5, 8), 0.06, (0.7, 0.73, 0.78))
    F.varld((0.6, 0.64, 0.7), 0.07)
    # dagsljus utifrån genom entrén och det höga fönstret
    F.ljus_yta("dagsljus_ent", (ex, D + 1.4, 2.4), (ex - 0.5, 3.0, 0.4), (3.0, 4.0), 1300, (0.78, 0.85, 1.0))
    F.ljus_yta("dagsljus_fonster", (wx, D + 1.0, wz + 0.4), (wx + 0.5, 4.0, 0.5), (1.5, 2.4), 350, (0.78, 0.85, 1.0))
    for n_ in ("dagsljus_ent", "dagsljus_fonster"):
        bpy.data.objects[n_].visible_camera = False
        bpy.data.objects[n_].visible_glossy = False
        bpy.data.objects[n_].visible_transmission = False
    F.ljus_yta("himmel_ute", (ex, D + 6, 9), (ex, D + 6, 0), (12, 8), 70, (0.8, 0.85, 0.95))

    # --- trappan upp, längs vänster vägg mot entrén ---
    tx0, tb = -B / 2, 1.5
    steg, steghojd, stegdjup, ty0 = 14, 0.18, 0.27, 6.4
    sten = F.mat_sten((0.45, 0.43, 0.39), 2.0, 0.6, 0.3)
    lopare = F.mat_tyg((0.22, 0.05, 0.04), 0.3, 80)
    trapp = []
    for i in range(steg):
        y = ty0 + i * stegdjup
        z = (i + 1) * steghojd
        trapp.append(F.lada("trappsteg", (tb, stegdjup, z), (tx0 + tb / 2, y + stegdjup / 2, z / 2), sten, avfasning=0.01))
        trapp.append(F.lada("trapplopare", (0.9, stegdjup + 0.01, 0.012), (tx0 + tb / 2 + 0.05, y + stegdjup / 2 - 0.005, z + 0.004), lopare, avfasning=0.003))
        trapp.append(F.cylinder("trappstang", 0.008, 0.98, (tx0 + tb / 2 + 0.05, y + 0.03, z + 0.015), mass, rot=(0, math.pi / 2, 0)))
    ztopp = steg * steghojd
    ylanding = ty0 + steg * stegdjup
    trapp.append(F.lada("vilplan", (tb, D - ylanding, ztopp), (tx0 + tb / 2, (ylanding + D) / 2, ztopp / 2), sten, avfasning=0.01))
    # räcke på den öppna sidan
    rx = tx0 + tb - 0.05
    for i in range(steg):
        for j in range(2):
            y = ty0 + i * stegdjup + 0.07 + j * 0.135
            z = (i + 1) * steghojd
            trapp.append(F.cylinder("baluster", 0.017, 0.9, (rx, y, z + 0.45), svart, sidor=8))
    L = math.hypot(steg * stegdjup, ztopp)
    ang = math.atan2(ztopp, steg * stegdjup)
    trapp.append(F.cylinder("handledare", 0.035, L + 0.3, (rx, ty0 + steg * stegdjup / 2, ztopp / 2 + 0.95), mahogny,
                            rot=(-(math.pi / 2 - ang), 0, 0), sidor=16))
    trapp.append(F.cylinder("trappstolpe", 0.07, 1.15, (rx, ty0 - 0.05, 0.575), mahogny, sidor=8, avfasning=0.01))
    trapp.append(F.klot("stolpknopp", 0.07, (rx, ty0 - 0.05, 1.2), mass))
    trapp.append(F.lada("vange", (0.06, L, 0.3), (rx + 0.03, ty0 + steg * stegdjup / 2, ztopp / 2 + 0.05), ek,
                        rot=(ang, 0, 0), avfasning=0.01))

    # --- portvaktens disk i mahogny, vinkelrätt mot vänster vägg, framsidan mot rummet (+X) ---
    dx, dy0, dy1, dh = -1.75, 3.9, 6.1, 1.05
    disk = F.grupp("disk")
    dd = [F.lada("disk_front", (0.08, dy1 - dy0, dh - 0.05), (dx, (dy0 + dy1) / 2, (dh - 0.05) / 2), mahogny, avfasning=0.01),
          F.lada("disk_skiva", (0.75, dy1 - dy0 + 0.1, 0.05), (dx - 0.3, (dy0 + dy1) / 2, dh - 0.025), mahogny, avfasning=0.012),
          F.lada("disk_sockel", (0.12, dy1 - dy0, 0.14), (dx + 0.01, (dy0 + dy1) / 2, 0.07), F.mat_tra((0.06, 0.03, 0.015), 1.5, 0.4)),
          F.lada("disk_gavel", (0.7, 0.08, dh - 0.05), (dx - 0.32, dy0, (dh - 0.05) / 2), mahogny, avfasning=0.01)]
    n = 4
    for i in range(n):
        yy = dy0 + (i + 0.5) * (dy1 - dy0) / n
        dd.append(F.lada("disk_fyllning", (0.04, (dy1 - dy0) / n - 0.16, dh - 0.38), (dx + 0.05, yy, dh / 2 - 0.02), mahogny, avfasning=0.02))
    dd.append(F.lada("disk_list", (0.06, dy1 - dy0 + 0.04, 0.05), (dx + 0.05, (dy0 + dy1) / 2, dh - 0.09), mahogny, avfasning=0.015))
    # på disken: liggare, papper, askkopp, besöksbok, ringklocka
    dz = dh
    dd.append(F.lada("disk_bok", (0.32, 0.45, 0.04), (dx - 0.25, 5.15, dz + 0.02), F.mat_lader((0.25, 0.06, 0.04)), rot=(0, 0, 0.1), avfasning=0.006))
    dd.append(F.lada("disk_bok_sidor", (0.3, 0.43, 0.006), (dx - 0.25, 5.15, dz + 0.043), F.mat_papper((0.82, 0.78, 0.66)), rot=(0, 0, 0.1), avfasning=0.002))
    dd.append(F.lada("disk_papper", (0.21, 0.29, 0.006), (dx - 0.5, 4.75, dz + 0.004), F.mat_papper((0.8, 0.78, 0.7)), rot=(0, 0, -0.3), avfasning=0.001))
    dd.append(F.cylinder("disk_ringklocka", 0.045, 0.04, (dx - 0.12, 5.6, dz + 0.02), mass, radie2=0.02))
    dd.append(F.cylinder("askkopp", 0.06, 0.022, (dx - 0.2, 4.45, dz + 0.011), F.mat_glas((0.5, 0.55, 0.5), 0.1), avfasning=0.006))
    cig = F.cylinder("cigarett", 0.004, 0.07, (dx - 0.18, 4.45, dz + 0.03), F.mat_papper((0.9, 0.88, 0.84)), rot=(0, 1.3, 0.3))
    dd.append(cig)
    dd.append(F.klot("glod", 0.004, (dx - 0.15, 4.45, dz + 0.035), F.mat_ljus((1, 0.35, 0.1), 15)))
    F.koppla(dd, disk)
    tel = telefon(F, "telefon")
    placera(tel, (dx - 0.3, 5.75, dz), math.pi / 2 + 0.35)
    F.koppla(tel, disk)
    lampa = F.lampa_bord("bankirlampa", (dx - 0.38, 4.85, dz), energi=30, rot_z=math.pi / 2 + 0.2)
    F.koppla(lampa, disk)
    F.ljus_punkt("bankirlampa_sken", (dx - 0.38, 4.85, dz + 0.22), 12, (1, 0.75, 0.45), 0.05)
    F.yta(disk, "disk")
    # rökslinga från askkoppen
    # stol bakom disken och nyckelskåp på väggen
    F.stol("portierstol", (-2.95, 4.5, 0), rot_z=math.pi / 2 + 0.6)
    nyck = F.grupp("nyckelskap")
    nd = [F.lada("nyckelskap_lada", (0.08, 0.7, 0.55), (-B / 2 + 0.07, 4.5, 1.9), mahogny, avfasning=0.01)]
    for i in range(5):
        for j in range(3):
            nd.append(F.cylinder("nyckelkrok", 0.006, 0.04, (-B / 2 + 0.13, 4.25 + i * 0.12, 1.75 + j * 0.15), mass, rot=(0, math.pi / 2, 0), sidor=8))
            if (i + j) % 3:
                nd.append(F.lada("nyckel", (0.005, 0.02, 0.06), (-B / 2 + 0.15, 4.25 + i * 0.12, 1.71 + j * 0.15), mass, avfasning=0))
    F.koppla(nd, nyck)

    # portvakten: mörkblå uniformsrock, skärmmössa, mustasch. Står bakom disken och tittar mot entrén/kameran.
    pp = (-2.75, 5.05, 0)
    prot = math.pi / 2 - 0.3
    port = F.figur("portier", pp, rot_z=prot, hojd=1.8, rock=(0.03, 0.04, 0.1), hatt=False, har=(0.2, 0.18, 0.16),
                   hud=(0.58, 0.4, 0.32), armar="bord", axelbredd=1.08, byxor=(0.02, 0.025, 0.06))
    k_ = 1.8 / 1.78
    hc = Vector((0, -0.01 * k_, (1.49 + 0.19) * k_))
    mm = F.mat_tyg((0.025, 0.03, 0.08), 0.1, 500)
    md = [F.cylinder("mossa_kulle", 0.108, 0.075, hc + Vector((0, 0.005, 0.1)), mm, radie2=0.118, sidor=40),
          F.cylinder("mossa_topp", 0.122, 0.02, hc + Vector((0, 0.01, 0.145)), mm, sidor=40),
          F.cylinder("mossa_band", 0.11, 0.03, hc + Vector((0, 0.005, 0.075)), F.mat_lack((0.01, 0.01, 0.012), 0.2), sidor=40),
          F.klot("mossa_skarm", 0.1, hc + Vector((0, -0.09, 0.07)), F.mat_lack((0.01, 0.01, 0.01), 0.15), skala=(0.95, 0.55, 0.08)),
          F.klot("mossa_marke", 0.018, hc + Vector((0, -0.112, 0.11)), mass, skala=(1, 0.3, 1)),
          F.lada("mustasch", (0.055, 0.02, 0.014), hc + Vector((0, -0.098 * k_, -0.033)), F.mat_tyg((0.14, 0.12, 0.1), 0.1, 500), avfasning=0.006)]
    for i in range(4):
        md.append(F.klot("uniformsknapp", 0.012, Vector((0.0, -0.125 * k_, (1.33 - i * 0.12) * k_)), mass, skala=(1, 0.5, 1)))
    mg = F.grupp("mossagrupp")
    F.koppla(md, mg)
    mg.parent = port
    mg.matrix_parent_inverse.identity()
    F.yta(port, "portier")

    # --- hissen med saxgaller i höger vägg (vägen ner till arkivet) ---
    hb, hh = hy1 - hy0, 2.45
    hyc = (hy0 + hy1) / 2
    F.hal(r["vagg_h"], (B / 2, hyc, hh / 2), (0.4, hb - 0.1, hh))
    hiss = F.grupp("hiss")
    hk = F.mat_tra((0.2, 0.11, 0.05), 2.0, 0.4)
    hd = [F.lada("hisskorg_golv", (1.5, hb, 0.05), (B / 2 + 0.9, hyc, 0.0), F.mat_tra((0.12, 0.07, 0.035), 2, 0.6), avfasning=0),
          F.lada("hisskorg_bak", (0.05, hb, hh + 0.2), (B / 2 + 1.6, hyc, hh / 2), hk, avfasning=0),
          F.lada("hisskorg_v", (1.5, 0.05, hh + 0.2), (B / 2 + 0.9, hy0 + 0.03, hh / 2), hk, avfasning=0),
          F.lada("hisskorg_h", (1.5, 0.05, hh + 0.2), (B / 2 + 0.9, hy1 - 0.03, hh / 2), hk, avfasning=0),
          F.lada("hisskorg_tak", (1.5, hb, 0.05), (B / 2 + 0.9, hyc, hh + 0.05), hk, avfasning=0),
          F.lada("hiss_omfattning_v", (0.08, 0.14, hh + 0.12), (B / 2 - 0.03, hy0 - 0.02, (hh + 0.12) / 2), mass, avfasning=0.01),
          F.lada("hiss_omfattning_h", (0.08, 0.14, hh + 0.12), (B / 2 - 0.03, hy1 + 0.02, (hh + 0.12) / 2), mass, avfasning=0.01),
          F.lada("hiss_omfattning_o", (0.08, hb + 0.18, 0.14), (B / 2 - 0.03, hyc, hh + 0.06), mass, avfasning=0.01),
          F.lada("hiss_handledare", (0.05, 0.05, 0.6), (B / 2 + 1.55, hyc, 0.95), mass, rot=(math.pi / 2, 0, 0), avfasning=0.01)]
    hd.append(F.klot("hiss_lampa", 0.05, (B / 2 + 0.9, hyc, hh - 0.05), F.mat_ljus((1, 0.8, 0.55), 8)))
    hd.append(F.ljus_punkt("hiss_ljus", (B / 2 + 0.9, hyc, hh - 0.15), 15, (1, 0.78, 0.5), 0.05))
    # våningsvisare (halvcirkel i mässing med pil) och anropsknapp
    # våningsvisare: en rad små rutor (B G 1 2 3 4), "B" tänd
    for i, t in enumerate("BG1234"):
        yy = hyc + 0.3 - i * 0.12
        hd.append(F.lada("hiss_visarruta", (0.02, 0.09, 0.09), (B / 2 - 0.04, yy, hh + 0.4),
                         F.mat_ljus((1, 0.75, 0.4), 3) if i == 1 else F.mat_lack((0.35, 0.3, 0.22), 0.3), avfasning=0.005))
    hd.append(F.lada("hiss_visarplatta", (0.02, 0.85, 0.16), (B / 2 - 0.03, hyc, hh + 0.4), mass, avfasning=0.01))
    hd.append(F.lada("hiss_knapplatta", (0.02, 0.1, 0.22), (B / 2 - 0.03, hy0 - 0.25, 1.3), mass, avfasning=0.006))
    hd.append(F.klot("hiss_knapp", 0.018, (B / 2 - 0.045, hy0 - 0.25, 1.33), F.mat_lack((0.8, 0.75, 0.6), 0.3)))
    hd.append(F.text("hiss_skylt", "LIFT", (B / 2 - 0.035, hyc, hh + 0.82), 0.12, mass, rot=(math.pi / 2, 0, -math.pi / 2), djup=0.005))
    gal = saxgaller(F, "saxgaller", hb - 0.08, hh - 0.05, mass)
    placera(gal, (B / 2 - 0.07, hyc, 0), -math.pi / 2)
    hd.append(gal)
    F.koppla(hd, hiss)
    F.yta(hiss, "utgang:ner")

    # --- anslagstavlan på höger vägg ---
    ax, ay, az, abr, ahj = B / 2 - 0.04, 8.15, 1.95, 1.3, 0.95
    tavla = F.grupp("anslagstavla")
    kork = F.mat_sten((0.38, 0.27, 0.17), 6.0, 0.9, 0.25)
    td = [F.lada("tavla_kork", (0.03, abr, ahj), (ax - 0.02, ay, az), kork, avfasning=0),
          F.lada("tavla_ram_o", (0.05, abr + 0.08, 0.05), (ax - 0.03, ay, az + ahj / 2 + 0.02), ek, avfasning=0.01),
          F.lada("tavla_ram_n", (0.05, abr + 0.08, 0.05), (ax - 0.03, ay, az - ahj / 2 - 0.02), ek, avfasning=0.01),
          F.lada("tavla_ram_v", (0.05, 0.05, ahj + 0.08), (ax - 0.03, ay - abr / 2 - 0.02, az), ek, avfasning=0.01),
          F.lada("tavla_ram_h", (0.05, 0.05, ahj + 0.08), (ax - 0.03, ay + abr / 2 + 0.02, az), ek, avfasning=0.01)]
    lappar = [
        (_tex_lapp(1, ["All staff are reminded", "that passes must be", "shown to the", "Commissionaire on", "entering and leaving", "the building.", "", "  Establishment Officer"],
                   rubrik="NOTICE", fs=19), (0.3, 0.4), (-0.38, 0.17), 0.03),
        (_tex_lapp(2, ["FIRE DRILL", "", "Thursday 17th January", "11.00 hrs.", "All floors.", "Lifts are NOT to", "be used."],
                   (300, 300), (230, 226, 210), fs=20), (0.26, 0.26), (0.05, 0.22), -0.05),
        (_tex_lapp(3, ["Owing to the weather", "the canteen will close", "at 2.30 p.m. until", "further notice."],
                   (340, 220), (205, 214, 200), rubrik="CANTEEN", fs=18), (0.3, 0.2), (0.4, 0.18), 0.04),
        (_tex_lapp(4, ["LOST: black umbrella,", "malacca handle.", "Apply Room 214."], (320, 160), (226, 218, 196), fs=18),
         (0.24, 0.12), (0.0, -0.15), 0.06),
        (_tex_lapp(5, ["Radiators must not", "be obstructed.", "Fuel economy is", "everyone's duty."], (300, 260),
                   (215, 200, 170), "LiberationSerif-Italic.ttf", rubrik="HEATING", fs=19), (0.24, 0.21), (-0.38, -0.25), -0.04),
        (_tex_lapp(6, ["Staff Social Club", "Bridge evening", "POSTPONED"], (280, 200), (232, 230, 222), fs=18),
         (0.2, 0.15), (0.42, -0.22), 0.02),
    ]
    stift = F.mat_lack((0.6, 0.08, 0.05), 0.3)
    for i, (fil, (w, h), (u, v), rr) in enumerate(lappar):
        pl = F.plan(f"lapp{i}", (w, h), (ax - 0.04 - i * 0.001, ay - u, az + v), F.mat_bild(fil, 0.85), rot=(math.pi / 2, rr, -math.pi / 2))
        td.append(pl)
        td.append(F.klot("haftstift", 0.008, (ax - 0.045 - i * 0.001, ay - u, az + v + h / 2 - 0.02), stift))
    F.koppla(td, tavla)
    F.yta(tavla, "anslagstavla")

    # --- väggklockan ovanför entrén ---
    kl = F.grupp("klocka")
    kc = Vector((ex, D - 0.06, 4.47))
    kd = [F.cylinder("klocka_hus", 0.48, 0.1, kc + Vector((0, 0.02, 0)), mahogny, rot=(math.pi / 2, 0, 0), sidor=48, avfasning=0.02)]
    bpy.ops.mesh.primitive_torus_add(major_radius=0.44, minor_radius=0.035, location=kc + Vector((0, -0.04, 0)), rotation=(math.pi / 2, 0, 0),
                                     major_segments=48, minor_segments=10)
    ring = bpy.context.object; ring.name = "klocka_ring"; ring.data.materials.append(mass); F._jamn(ring)
    kd.append(ring)
    tavlan = F.plan("klocka_tavla", (0.86, 0.86), kc + Vector((0, -0.035, 0)), mat_bild_alfa(F, _tex_klocka(), 0.5), rot=(math.pi / 2, 0, 0))
    kd.append(tavlan)
    F.koppla(kd, kl)
    F.yta(kl, "klocka")

    # --- övriga detaljer ---
    # radiator under fönstret, paraplyställ, bänk
    rad = F.grupp("radiator")
    gj = F.mat_lack((0.32, 0.3, 0.26), 0.5)
    rd = [F.lada("radiator_fot", (1.2, 0.18, 0.04), (0, 0, 0.1), gj, avfasning=0.005)]
    for i in range(14):
        rd.append(F.lada("radiator_led", (0.06, 0.16, 0.75), (-0.6 + i * 0.085 + 0.04, 0, 0.5), gj, avfasning=0.02))
    F.koppla(rd, rad)
    placera(rad, (B / 2 - 0.15, 1.3, 0), math.pi / 2)
    pst = F.cylinder("paraplystall", 0.13, 0.6, (ex + eb / 2 + 0.35, D - 0.3, 0.3), F.mat_metall((0.55, 0.42, 0.22), 0.35), sidor=24)
    for i, (dxp, dyp, c) in enumerate([(-0.03, 0.02, (0.02, 0.02, 0.02)), (0.04, -0.02, (0.05, 0.04, 0.03))]):
        F.cylinder("paraply", 0.035, 0.9, (ex + eb / 2 + 0.35 + dxp, D - 0.3 + dyp, 0.75), F.mat_tyg(c, 0.2), radie2=0.012,
                   rot=(0.1 * (i - 0.5), 0.08, 0))
    bank = F.grupp("vantebank")
    bd = [F.lada("bank_sits", (0.45, 1.8, 0.06), (0, 0, 0.46), ek, avfasning=0.01),
          F.lada("bank_rygg", (0.05, 1.8, 0.5), (0.2, 0, 0.75), ek, avfasning=0.01)]
    for s in (-1, 1):
        bd.append(F.lada("bank_gavel", (0.45, 0.05, 0.46), (0, s * 0.85, 0.23), ek, avfasning=0.01))
    F.koppla(bd, bank)
    bank.location = (B / 2 - 0.3, 3.45, 0)
    # takpendlar med opalglaskupor
    opal = F.mat_ljus((1, 0.86, 0.66), 4.0)
    for (lx, ly) in [(-0.4, 4.6)]:
        F.cylinder("pendel_stang", 0.01, 1.4, (lx, ly, H - 0.7), mass)
        F.klot("pendel_kupa", 0.2, (lx, ly, H - 1.55), opal, skala=(1, 1, 0.9))
        F.cylinder("pendel_hatt", 0.08, 0.1, (lx, ly, H - 1.38), mass, radie2=0.05)
        F.ljus_punkt("pendel_ljus", (lx, ly, H - 1.55), 70, (1, 0.8, 0.55), 0.2)
    # cigarettrök i luften och dimma som dragit in
    F.dimma((B, D, H), (0, D / 2, H / 2), 0.008, (0.88, 0.88, 0.9), anisotropi=0.45, brus=0.6)

    F.kamera((0.15, 0.45, 1.62), (0.65, 10.0, 1.95), 20)
    F.ljus_yta("fyll", (0.0, 0.6, 3.5), (0.5, 6, 1.0), (2.0, 2.0), 20, (0.85, 0.88, 1.0))
    F.exponering(0.25)
    return {}


# ---------------------------------------------------------------------------
#  Scen 2: arkivet i källaren
# ---------------------------------------------------------------------------
def registret(F):
    """Arkivet (Registry) i källaren: lågt valv, stålhyllor, kortregister, mikrofiche, gallerbur."""
    B, D, HV = 6.6, 12.0, 2.05      # bredd, djup, väggens höjd (valvets fot)
    pil = 0.75
    golv = F.mat_sten((0.24, 0.23, 0.21), 1.5, 0.75, 0.35)
    puts = F.mat_puts((0.5, 0.48, 0.41), 0.4, 2.5)
    r = F.rum(B, D, HV, golv, puts, tak=False, lister=True, listmat=F.mat_lack((0.12, 0.13, 0.12), 0.5), utan=("fram",))
    Y0 = -1.8      # rummet fortsätter bakom kameran
    F.lada("golv_fram", (B + 0.24, -Y0, 0.12), (0, Y0 / 2, -0.06), golv, avfasning=0)
    for sx in (-1, 1):
        F.lada("vagg_fram_sida", (0.12, -Y0, HV), (sx * (B / 2 + 0.06), Y0 / 2, HV / 2), puts, avfasning=0)
    F.lada("vagg_fram", (B + 0.24, 0.12, HV), (0, Y0 - 0.06, HV / 2), puts, avfasning=0)
    vitkalk = F.mat_puts((0.52, 0.5, 0.44), 0.35, 1.5)
    _valv(F, "valv", B + 0.24, D - Y0 + 0.24, HV, pil, vitkalk, y0=Y0 - 0.12)
    # gavelväggarna upp till valvet
    for y in (Y0 - 0.06, D + 0.06):
        F.lada("gavel", (B + 0.2, 0.12, pil + 0.3), (0, y, HV + (pil + 0.3) / 2), puts, avfasning=0)
    # gjorda bågar (tegelribbor) tvärs över
    tegel = F.mat_tegel((0.3, 0.17, 0.1), (0.4, 0.38, 0.34), 1.0, 0.55)
    for y in (2.6, 6.4, 10.2):
        ribba = _valv(F, "ribba", B, 0.35, HV - 0.06, pil, tegel, y0=y, tjocklek=0.1)
        ribba.modifiers["tjocklek"].offset = -1.0
        F.lada("pilaster", (0.12, 0.35, HV), (-B / 2 + 0.06, y + 0.175, HV / 2), tegel, avfasning=0.01)
        F.lada("pilaster", (0.12, 0.35, HV), (B / 2 - 0.06, y + 0.175, HV / 2), tegel, avfasning=0.01)
    # rör längs valvet
    ror = F.mat_lack((0.25, 0.25, 0.23), 0.55)
    for x, rr in ((-2.7, 0.05), (-2.45, 0.03), (2.6, 0.06)):
        F.cylinder("ror", rr, D - Y0, (x, (D + Y0) / 2, HV + 0.05), ror, rot=(math.pi / 2, 0, 0), sidor=16)
    F.cylinder("kabel", 0.012, D, (0.9, D / 2, HV + pil - 0.08), F.mat_enkel((0.03, 0.03, 0.03), 0.6), rot=(math.pi / 2, 0, 0), sidor=8)

    gra = F.mat_lack((0.36, 0.37, 0.36), 0.5)
    mappar = [F.mat_papper((0.62, 0.5, 0.33)), F.mat_papper((0.55, 0.42, 0.26)), F.mat_papper((0.72, 0.64, 0.48)),
              F.mat_papper((0.48, 0.36, 0.22)), F.mat_papper((0.78, 0.72, 0.58)), F.mat_papper((0.4, 0.3, 0.2))]
    mass = F.mat_metall((0.72, 0.53, 0.27), 0.3)
    papp = F.mat_papper((0.85, 0.82, 0.72))
    morktra = F.mat_tra((0.2, 0.11, 0.05), 2.0, 0.45)

    # --- stålhyllor: rader längs Y på vänster sida bakom disken, och längs väggarna ---
    for i, x in enumerate((-0.85, -2.55)):
        h = stalhylla(F, f"hyllrad{i}", 3.6, 2.0, 0.45, 6, gra, mappar, seed=10 + i)
        placera(h, (x, 6.2, 0), math.pi / 2)            # framsidan mot -X? (lokal -Y -> +X)
        h2 = stalhylla(F, f"hyllrad{i}b", 3.6, 2.0, 0.45, 6, gra, mappar, seed=20 + i)
        placera(h2, (x - 0.47, 9.8, 0), -math.pi / 2)    # baksidan: mot -X
    placera(stalhylla(F, "hylla_vagg_h", 2.4, 2.0, 0.4, 6, gra, mappar, seed=32), (B / 2 - 0.22, 9.6, 0), -math.pi / 2)
    placera(stalhylla(F, "hylla_bak", 1.9, 2.0, 0.4, 6, gra, mappar, seed=33), (-B / 2 + 0.05, D - 0.22, 0), 0)

    # --- gallerburen längst in till höger, med hänglås ---
    gx0, gx1, gy0 = 0.35, B / 2, 9.7
    galler = F.grupp("galler")
    nat = mat_nat(F, (0.22, 0.22, 0.21), 0.05, 0.07)
    jarn = F.mat_lack((0.1, 0.1, 0.1), 0.45)
    gh = HV + 0.25
    gd = [F.lada("bur_nat_fram", (gx1 - gx0, 0.01, gh), ((gx0 + gx1) / 2, gy0, gh / 2), nat, avfasning=0),
          F.lada("bur_nat_sida", (0.01, D - gy0, gh), (gx0, (gy0 + D) / 2, gh / 2), nat, avfasning=0)]
    for x in (gx0, gx0 + 1.0, gx0 + 1.95, gx1 - 0.05):
        gd.append(F.lada("bur_stolpe", (0.05, 0.05, gh), (x, gy0, gh / 2), jarn, avfasning=0.004))
    for z in (0.03, 1.1, gh - 0.03):
        gd.append(F.lada("bur_regel", (gx1 - gx0, 0.04, 0.04), ((gx0 + gx1) / 2, gy0, z), jarn, avfasning=0.004))
        gd.append(F.lada("bur_regel_sida", (0.04, D - gy0, 0.04), (gx0, (gy0 + D) / 2, z), jarn, avfasning=0.004))
    gd.append(F.lada("bur_stolpe_sida", (0.05, 0.05, gh), (gx0, (gy0 + D) / 2, gh / 2), jarn, avfasning=0.004))
    # dörren i nätet (mellan stolpe 1 och 2): ram, gångjärn, regel och hänglås
    dxa, dxb = gx0 + 1.0, gx0 + 1.95
    for x in (dxa + 0.04, dxb - 0.04):
        gd.append(F.lada("bur_dorr_ram", (0.035, 0.035, 1.95), (x, gy0 - 0.03, 1.0), jarn, avfasning=0.003))
    for z in (0.05, 1.0, 1.97):
        gd.append(F.lada("bur_dorr_ram", (dxb - dxa - 0.04, 0.035, 0.035), ((dxa + dxb) / 2, gy0 - 0.03, z), jarn, avfasning=0.003))
    gd.append(F.lada("bur_regel_las", (0.22, 0.03, 0.04), (dxb - 0.05, gy0 - 0.06, 1.05), jarn, avfasning=0.004))
    las = F.mat_metall((0.62, 0.48, 0.24), 0.3)
    gd.append(F.lada("hanglas", (0.07, 0.03, 0.08), (dxb - 0.02, gy0 - 0.09, 0.97), las, avfasning=0.01))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.028, minor_radius=0.007, location=(dxb - 0.02, gy0 - 0.09, 1.03),
                                     rotation=(math.pi / 2, 0, 0), major_segments=24, minor_segments=8)
    bygel = bpy.context.object; bygel.name = "hanglas_bygel"; bygel.data.materials.append(F.mat_metall((0.7, 0.7, 0.7), 0.25)); F._jamn(bygel)
    gd.append(bygel)
    gd.append(F.lada("bur_skylt", (0.36, 0.01, 0.16), ((dxa + dxb) / 2, gy0 - 0.05, 1.45), F.mat_lack((0.55, 0.06, 0.04), 0.4), avfasning=0.003))
    gd.append(F.text("bur_skylttext", "SECRET", ((dxa + dxb) / 2, gy0 - 0.057, 1.47), 0.06, F.mat_lack((0.9, 0.88, 0.8), 0.4), djup=0.001))
    gd.append(F.text("bur_skylttext2", "NO ADMITTANCE", ((dxa + dxb) / 2, gy0 - 0.057, 1.415), 0.03, F.mat_lack((0.9, 0.88, 0.8), 0.4), djup=0.001))
    F.koppla(gd, galler)
    F.yta(galler, "galler")
    # inne i buren: hyllor med akter med röda ränder och ett kassaskåp
    rodmapp = [F.mat_papper((0.62, 0.52, 0.36)), F.mat_papper((0.55, 0.12, 0.08)), F.mat_papper((0.7, 0.62, 0.46))]
    placera(stalhylla(F, "hylla_bur", 2.6, 2.0, 0.4, 6, gra, rodmapp, seed=40), (gx0 + 0.25, D - 0.25, 0), 0)
    F.lada("kassaskap", (0.7, 0.6, 1.1), (gx1 - 0.6, gy0 + 1.0, 0.55), F.mat_lack((0.16, 0.2, 0.16), 0.4), avfasning=0.02)
    F.cylinder("kassaskap_ratt", 0.07, 0.03, (gx1 - 0.6, gy0 + 0.69, 0.75), mass, rot=(math.pi / 2, 0, 0))

    # --- hissen (utgång upp): saxgaller i bakväggen, mitt för gången ---
    hx, hb, hh = -0.7, 1.15, 2.0
    F.hal(r["vagg_bak"], (hx, D, hh / 2), (hb, 0.5, hh))
    hiss = F.grupp("hiss")
    hk = F.mat_tra((0.18, 0.1, 0.045), 2.0, 0.45)
    hd = [F.lada("hisskorg_bak", (hb + 0.2, 0.05, hh + 0.2), (hx, D + 1.4, hh / 2), hk, avfasning=0),
          F.lada("hisskorg_v", (0.05, 1.5, hh + 0.2), (hx - hb / 2 - 0.02, D + 0.7, hh / 2), hk, avfasning=0),
          F.lada("hisskorg_h", (0.05, 1.5, hh + 0.2), (hx + hb / 2 + 0.02, D + 0.7, hh / 2), hk, avfasning=0),
          F.lada("hisskorg_golv", (hb + 0.2, 1.5, 0.05), (hx, D + 0.7, 0), F.mat_tra((0.1, 0.06, 0.03), 2, 0.6), avfasning=0),
          F.lada("hisskorg_tak", (hb + 0.2, 1.5, 0.05), (hx, D + 0.7, hh + 0.05), hk, avfasning=0),
          F.lada("hiss_omf_v", (0.1, 0.1, hh + 0.1), (hx - hb / 2 - 0.03, D - 0.05, (hh + 0.1) / 2), mass, avfasning=0.01),
          F.lada("hiss_omf_h", (0.1, 0.1, hh + 0.1), (hx + hb / 2 + 0.03, D - 0.05, (hh + 0.1) / 2), mass, avfasning=0.01),
          F.lada("hiss_omf_o", (hb + 0.16, 0.1, 0.1), (hx, D - 0.05, hh + 0.05), mass, avfasning=0.01),
          F.klot("hiss_lampa", 0.045, (hx, D + 0.7, hh - 0.05), F.mat_ljus((1, 0.8, 0.55), 10)),
          F.ljus_punkt("hiss_ljus", (hx, D + 0.7, hh - 0.2), 12, (1, 0.78, 0.5), 0.05),
          F.lada("hiss_skylt", (0.5, 0.02, 0.14), (hx, D - 0.11, hh + 0.25), F.mat_lack((0.1, 0.1, 0.1), 0.4), avfasning=0.003),
          F.text("hiss_skylttext", "LIFT  -  UP", (hx, D - 0.125, hh + 0.25), 0.07, mass, djup=0.002)]
    gal = saxgaller(F, "saxgaller", hb - 0.04, hh - 0.04, mass, steg=0.13)
    placera(gal, (hx, D - 0.12, 0))
    hd.append(gal)
    F.koppla(hd, hiss)
    F.yta(hiss, "utgang:upp")

    # --- arbetsdisken (luckan) med liggaren, till vänster ---
    dx0, dx1, dy, dh = -B / 2 + 0.05, -0.35, 4.5, 1.0
    disk = F.grupp("arkivdisk")
    dd = [F.lada("adisk_front", (dx1 - dx0, 0.06, dh - 0.04), ((dx0 + dx1) / 2, dy, (dh - 0.04) / 2), morktra, avfasning=0.008),
          F.lada("adisk_skiva", (dx1 - dx0 + 0.06, 0.62, 0.045), ((dx0 + dx1) / 2, dy + 0.26, dh - 0.022), F.mat_lader((0.08, 0.12, 0.07), 0.5), avfasning=0.008),
          F.lada("adisk_kant", (dx1 - dx0 + 0.08, 0.05, 0.05), ((dx0 + dx1) / 2, dy - 0.03, dh - 0.02), morktra, avfasning=0.01),
          F.lada("adisk_gavel", (0.06, 0.62, dh - 0.04), (dx1, dy + 0.27, (dh - 0.04) / 2), morktra, avfasning=0.008)]
    n = 4
    for i in range(n):
        xx = dx0 + (i + 0.5) * (dx1 - dx0) / n
        dd.append(F.lada("adisk_fyllning", ((dx1 - dx0) / n - 0.14, 0.03, dh - 0.3), (xx, dy - 0.04, dh / 2 - 0.02), morktra, avfasning=0.015))
    # skylt som hänger i kedjor från valvet ovanför disken
    dd.append(F.lada("adisk_skyltbrade", (0.7, 0.025, 0.14), (-2.4, dy + 0.1, 2.2), F.mat_lack((0.08, 0.09, 0.08), 0.4), avfasning=0.004))
    dd.append(F.text("adisk_skylt", "ENQUIRIES", (-2.4, dy + 0.085, 2.2), 0.075, F.mat_lack((0.85, 0.8, 0.65), 0.4), djup=0.001))
    for sx in (-0.3, 0.3):
        dd.append(F.cylinder("adisk_kedja", 0.004, 0.5, (-2.4 + sx, dy + 0.1, 2.52), F.mat_metall((0.4, 0.4, 0.4), 0.4), sidor=6))
    # papperskorg, stämplar, pennställ, spik med lappar
    dd.append(F.lada("stampeldyna", (0.12, 0.08, 0.02), (-2.65, dy + 0.3, dh + 0.01), F.mat_lack((0.1, 0.1, 0.3), 0.4), avfasning=0.004))
    for i in range(3):
        dd.append(F.cylinder("stampel", 0.015, 0.09, (-2.45 + i * 0.05, dy + 0.4, dh + 0.045), morktra))
    dd.append(F.lada("pappershog", (0.22, 0.3, 0.06), (-0.7, dy + 0.35, dh + 0.03), papp, rot=(0, 0, 0.15), avfasning=0.003))
    dd.append(F.lada("mapp_pa_disken", (0.24, 0.32, 0.015), (-2.3, dy + 0.25, dh + 0.008), mappar[0], rot=(0, 0, -0.25), avfasning=0.002))
    F.koppla(dd, disk)
    # liggaren: stor uppslagen bok
    lig = F.grupp("liggare")
    ltex = _tex_liggare()
    lc = Vector((0, 0, 0.0125))
    ld = [F.lada("liggare_parm", (0.9, 0.58, 0.025), lc, F.mat_lader((0.2, 0.06, 0.04), 0.55), avfasning=0.008)]
    for s in (-1, 1):
        sida = F.plan("liggare_sida", (0.43, 0.55), lc + Vector((s * 0.22, 0, 0.03)), F.mat_bild(ltex, 0.8), rot=(0, -s * 0.06, 0))
        # sätt UV så att varje sida får sin halva av bilden
        uv = sida.data.uv_layers.active.data
        for lp in uv:
            u, v = lp.uv
            lp.uv = ((u * 0.5) + (0.5 if s > 0 else 0.0), v)
        ld.append(sida)
        ld.append(F.lada("liggare_block", (0.43, 0.55, 0.025), lc + Vector((s * 0.22, 0, 0.016)), papp, rot=(0, -s * 0.06, 0), avfasning=0.004))
    ld.append(F.cylinder("liggare_penna", 0.005, 0.15, lc + Vector((0.3, -0.12, 0.05)), F.mat_lack((0.05, 0.05, 0.05), 0.2), rot=(0, math.pi / 2, 0.5)))
    F.koppla(ld, lig)
    # lutande ställ (pulpet) på disken
    stall = F.lada("liggare_pulpet", (0.95, 0.6, 0.04), (0, 0, 0), morktra, avfasning=0.006)
    F.koppla(stall, lig)
    stall.location = (0, 0, -0.02)
    lig.location = (-1.1, dy + 0.3, dh + 0.11)
    lig.rotation_euler = (0.25, 0, 0)
    F.lada("pulpet_stod", (0.9, 0.06, 0.16), (-1.1, dy + 0.55, dh + 0.08), morktra, avfasning=0.006)
    F.yta(lig, "liggare")

    # miss Pargeter bakom disken: grått uppsatt hår, glasögon, grå kofta, kjol
    parg = F.figur("pargeter", (-1.85, dy + 0.8, 0), rot_z=0.45, hojd=1.64, rock=(0.35, 0.33, 0.3), hatt=False,
                   har=(0.5, 0.49, 0.47), hud=(0.66, 0.5, 0.42), kjol=True, harlangd=0.6, glasogon=True, armar="bord",
                   axelbredd=0.9, krage=False, huvudvridning=0.15, byxor=(0.2, 0.2, 0.2))
    F.yta(parg, "pargeter")
    # grön emaljlampa lågt över disken (bakom henne, så att hon står i motljus)
    def emaljlampa(namn, plats, energi=60, langd=0.5):
        g = F.grupp(namn)
        gron = F.mat_lack((0.06, 0.2, 0.1), 0.3)
        vit = F.mat_lack((0.85, 0.84, 0.8), 0.3)
        d = [F.cylinder(namn + "_sladd", 0.004, langd, (0, 0, langd / 2), F.mat_enkel((0.02, 0.02, 0.02), 0.6)),
             F.cylinder(namn + "_skarm", 0.24, 0.16, (0, 0, -0.06), gron, radie2=0.04, sidor=32),
             F.cylinder(namn + "_insida", 0.22, 0.14, (0, 0, -0.065), vit, radie2=0.035, sidor=32),
             F.klot(namn + "_lampa", 0.04, (0, 0, -0.12), F.mat_ljus((1, 0.8, 0.55), 25)),
             F.ljus_spot(namn + "_ljus", (0, 0, -0.1), (0, 0, -3), energi * 6, (1, 0.8, 0.55), 110, 0.6, 0.06),
             F.ljus_punkt(namn + "_glod", (0, 0, -0.08), energi * 0.25, (1, 0.8, 0.55), 0.05)]
        oppna_botten(d[1]); oppna_botten(d[2])
        for o in (d[1], d[2]):
            for pol in o.data.polygons:
                pol.use_smooth = True
        F.koppla(d, g)
        g.location = plats
        return g
    emaljlampa("lampa_disk", (-1.9, dy + 1.3, HV + 0.1), 70, 0.6)
    F.ljus_spot("nyckel_parg", (-0.6, dy - 1.0, 2.3), (-1.85, dy + 0.8, 1.45), 10, (1, 0.85, 0.65), 25, 0.8, 0.3)
    emaljlampa("lampa_gang", (0.0, 7.6, HV + 0.3), 100, 0.45)
    emaljlampa("lampa_hylla", (-1.95, 8.6, HV + 0.3), 60, 0.45)
    emaljlampa("lampa_bur", (1.8, 8.9, HV + 0.25), 90, 0.5)
    emaljlampa("lampa_las", (1.9, 3.5, HV + 0.3), 30, 0.45)
    emaljlampa("lampa_fiche", (2.4, 6.0, HV + 0.25), 45, 0.5)
    # lysrör över hyllraderna (ett blinkar inte – det är bara kallt)
    for (lx, ly) in [(-1.95, 6.9)]:
        F.lada("lysror_armatur", (0.1, 1.25, 0.06), (lx, ly, HV + 0.45), F.mat_lack((0.6, 0.6, 0.58), 0.4), avfasning=0.01)
        F.cylinder("lysror", 0.018, 1.2, (lx, ly, HV + 0.4), F.mat_ljus((0.85, 0.95, 1.0), 6), rot=(math.pi / 2, 0, 0), sidor=12)
        F.ljus_yta("lysror_ljus", (lx, ly, HV + 0.38), (lx, ly, 0), (0.08, 1.2), 90, (0.85, 0.95, 1.0))

    # --- kortregistret: stort trälådskåp i förgrunden till höger ---
    kr = F.grupp("kortregister")
    kb, kh_, kd_ = 1.5, 1.32, 0.55
    ek = F.mat_tra((0.3, 0.17, 0.08), 2.0, 0.35)
    kd = [F.lada("kort_stomme", (kb, kd_, kh_ - 0.12), (0, 0, 0.12 + (kh_ - 0.12) / 2), ek, avfasning=0.008),
          F.lada("kort_topp", (kb + 0.06, kd_ + 0.04, 0.04), (0, 0, kh_ + 0.02), ek, avfasning=0.012),
          F.lada("kort_sockel", (kb - 0.04, kd_ - 0.04, 0.12), (0, 0, 0.06), F.mat_tra((0.15, 0.08, 0.04), 2, 0.5), avfasning=0.005)]
    ncol, nrow = 8, 9
    cw, ch = (kb - 0.06) / ncol, (kh_ - 0.2) / nrow
    for i in range(ncol):
        for j in range(nrow):
            x = -kb / 2 + 0.03 + (i + 0.5) * cw
            z = 0.15 + (j + 0.5) * ch
            ut = 0.03 if (i, j) == (5, 4) else 0.0
            kd.append(F.lada("kort_lada", (cw - 0.012, 0.02, ch - 0.012), (x, -kd_ / 2 - 0.005 - ut, z), ek, avfasning=0.004))
            kd.append(F.lada("kort_etikett", (0.05, 0.004, 0.022), (x, -kd_ / 2 - 0.017 - ut, z + 0.022), papp, avfasning=0))
            kd.append(F.lada("kort_handtag", (0.045, 0.015, 0.012), (x, -kd_ / 2 - 0.022 - ut, z - 0.018), mass, avfasning=0.003))
    # en utdragen låda med kort
    kd.append(F.lada("kort_utdragen", (cw - 0.02, 0.4, ch - 0.03), (-kb / 2 + 0.03 + 2.5 * cw, -kd_ / 2 - 0.15, 0.15 + 7.5 * ch - 0.005), ek, avfasning=0.003))
    for m_ in range(12):
        kd.append(F.lada("kort_kort", (cw - 0.04, 0.003, ch - 0.035), (-kb / 2 + 0.03 + 2.5 * cw, -kd_ / 2 - 0.3 + m_ * 0.022, 0.15 + 7.5 * ch + 0.01),
                         papp, rot=(0.15, 0, 0), avfasning=0))
    F.koppla(kd, kr)
    placera(kr, (-2.35, 2.2, 0), 0.38)
    F.yta(kr, "kortregister")

    # --- mikrofiche: skåp med breda grunda lådor och läsapparaten på ett eget bord (höger mittplan) ---
    fl = F.grupp("fichelador")
    gron = F.mat_lack((0.27, 0.31, 0.27), 0.45)
    fd = [F.lada("fiche_stomme", (1.0, 0.6, 1.05), (0, 0, 0.525), gron, avfasning=0.01)]
    for j in range(10):
        z = 0.08 + j * 0.095 + 0.045
        fd.append(F.lada("fiche_lada", (0.94, 0.02, 0.085), (0, -0.305, z), gron, avfasning=0.004))
        fd.append(F.lada("fiche_grepp", (0.18, 0.02, 0.014), (0, -0.322, z - 0.012), F.mat_metall((0.7, 0.7, 0.68), 0.3), avfasning=0.003))
        fd.append(F.lada("fiche_etikett", (0.08, 0.004, 0.03), (-0.3, -0.318, z + 0.012), papp, avfasning=0))
    F.koppla(fd, fl)
    placera(fl, (B / 2 - 0.35, 6.1, 0), -math.pi / 2)
    F.yta(fl, "fichelador")

    bord = F.grupp("lasbord")
    bd = [F.lada("lasbord_skiva", (0.9, 0.7, 0.04), (0, 0, 0.74), F.mat_tra((0.22, 0.13, 0.06), 1.5, 0.4), avfasning=0.006)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            bd.append(F.lada("lasbord_ben", (0.04, 0.04, 0.72), (sx * 0.4, sy * 0.3, 0.36), gra, avfasning=0.004))
    F.koppla(bd, bord)
    placera(bord, (1.55, 3.3, 0), -0.35)
    F.stol("lasstol", (2.35, 2.75, 0), rot_z=math.pi - 0.9, tra=F.mat_tra((0.2, 0.12, 0.06), 2, 0.4))
    las = F.grupp("lasapparat")
    bei = F.mat_lack((0.55, 0.53, 0.46), 0.4)
    la = [F.lada("las_fot", (0.5, 0.5, 0.1), (0, 0.05, 0.05), bei, avfasning=0.02),
          F.lada("las_hus", (0.52, 0.32, 0.5), (0, 0.12, 0.36), bei, rot=(-0.12, 0, 0), avfasning=0.03),
          F.lada("las_huv", (0.46, 0.3, 0.12), (0, 0.18, 0.66), bei, avfasning=0.03),
          F.lada("las_skarm", (0.4, 0.01, 0.32), (0, -0.045, 0.4), F.mat_ljus((0.62, 0.85, 0.72), 0.7), rot=(-0.12, 0, 0), avfasning=0),
          F.lada("las_skarmkant", (0.46, 0.03, 0.38), (0, -0.03, 0.4), F.mat_lack((0.1, 0.1, 0.1), 0.4), rot=(-0.12, 0, 0), avfasning=0.01),
          F.lada("las_visir_tak", (0.52, 0.24, 0.02), (0, -0.14, 0.6), bei, rot=(0.12, 0, 0), avfasning=0.005),
          F.lada("las_visir_v", (0.02, 0.24, 0.38), (-0.25, -0.14, 0.42), bei, avfasning=0.005),
          F.lada("las_visir_h", (0.02, 0.24, 0.38), (0.25, -0.14, 0.42), bei, avfasning=0.005),
          F.lada("las_bricka", (0.3, 0.2, 0.02), (0, -0.2, 0.11), F.mat_lack((0.15, 0.15, 0.15), 0.4), avfasning=0.005),
          F.cylinder("las_ratt", 0.025, 0.03, (0.22, -0.14, 0.15), F.mat_lack((0.05, 0.05, 0.05), 0.3), rot=(0, math.pi / 2, 0)),
          F.ljus_yta("las_sken", (0, -0.12, 0.42), (0, -2, 0.1), (0.4, 0.32), 6, (0.75, 0.95, 0.85))]
    F.koppla(la, las)
    placera(las, (1.6, 3.4, 0.76), -0.35)
    F.yta(las, "lasapparat")
    # fichekort på bordet
    F.lada("fichekort", (0.1, 0.15, 0.002), (1.3, 3.05, 0.762), F.mat_lack((0.1, 0.12, 0.13), 0.1), rot=(0, 0, 0.4), avfasning=0)
    F.lada("fichekort", (0.1, 0.15, 0.002), (1.42, 3.0, 0.763), F.mat_lack((0.12, 0.13, 0.14), 0.1), rot=(0, 0, 0.1), avfasning=0)

    # kartonger på golvet, en pall, en vagn
    for i, (x, y, rz) in enumerate([(0.7, 8.9, 0.1), (0.95, 9.2, -0.2), (-0.3, 5.3, 0.3)]):
        F.lada("kartong_golv", (0.4, 0.3, 0.28), (x, y, 0.14 + (0.28 if i == 1 and False else 0)), mappar[i % 3], rot=(0, 0, rz), avfasning=0.008)
    F.lada("kartong_golv2", (0.38, 0.3, 0.26), (0.78, 9.0, 0.41), mappar[4], rot=(0, 0, 0.3), avfasning=0.008)
    F.cylinder("brandhink", 0.12, 0.28, (-0.1, 5.75, 0.14), F.mat_lack((0.5, 0.06, 0.04), 0.35), radie2=0.15)
    F.text("brandhink_text", "FIRE", (-0.1, 5.61, 0.18), 0.05, F.mat_lack((0.9, 0.85, 0.7), 0.4), djup=0.001)

    # damm i luften
    F.dimma((B, D - Y0, HV + pil), (0, (D + Y0) / 2, (HV + pil) / 2), 0.014, (0.92, 0.9, 0.85), anisotropi=0.55, brus=0.4)
    F.varld((0.01, 0.01, 0.012), 1.0)
    F.kamera((0.55, -1.2, 1.6), (-0.2, 11.0, 0.95), 22)
    F.ljus_yta("fyll", (0.6, -1.0, 2.3), (0, 5, 0.6), (1.5, 1.0), 15, (1.0, 0.92, 0.8))
    F.exponering(0.85)
    return {}


SCENER = {"avdelningen": avdelningen, "registret": registret}
