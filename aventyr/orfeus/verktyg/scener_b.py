"""Scener: gatan i Pimlico (gata) och St James's Park (park), januari 1963."""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

TEX = Path(__file__).resolve().parent / "texturer"


# ---------------------------------------------------------------------------
#  Hjälpfunktioner för scenerna i den här filen
# ---------------------------------------------------------------------------
class Mat:
    """Materialcache: samma material återanvänds i hela scenen (färre material = snabbare)."""

    def __init__(self, F):
        self.F = F
        self.c = {}

    def __call__(self, nyckel, skapa):
        if nyckel not in self.c:
            self.c[nyckel] = skapa()
        return self.c[nyckel]

    @property
    def sno(self):
        return self("sno", lambda: self.F.mat_sno((0.82, 0.84, 0.88)))

    @property
    def jarn(self):
        return self("jarn", lambda: self.F.mat_lack((0.025, 0.027, 0.027), 0.45))


def kopia(o, plats, rot=None, skala=None):
    """Länkad kopia (delar nät och material) av objektet o."""
    n = o.copy()
    bpy.context.scene.collection.objects.link(n)
    n.parent = None
    n.location = plats
    if rot is not None:
        n.rotation_euler = rot
    if skala is not None:
        n.scale = skala
    return n


def stang(F, namn, a, b, r, mat, sidor=10):
    """Cylinder mellan punkterna a och b."""
    a, b = Vector(a), Vector(b)
    c = F.cylinder(namn, r, (b - a).length, (a + b) / 2, mat, sidor=sidor)
    c.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return c


def halvskiva(namn, r, plats, mat, n=24):
    """Halv cirkelskiva i XZ-planet (överljusfönster), mot -Y, med mittpunkt (rakt ned) i plats."""
    v = [(0, 0, 0)] + [(r * math.cos(math.pi * i / n), 0, r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    f = [(0, i + 1, i + 2) for i in range(n)]
    me = bpy.data.meshes.new(namn)
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new(namn, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = plats
    me.materials.append(mat)
    return o


def mat_bild_ljus(fil, styrka=3.0):
    """Bild som lyser (upplyst skylt)."""
    m = bpy.data.materials.new("bildljus")
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(fil))
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], t.inputs["Vector"])
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = styrka
    nt.links.new(t.outputs["Color"], e.inputs["Color"])
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    return m


def rok(namn, plats, radie, tathet=0.5, farg=(0.75, 0.75, 0.78), skala=(1, 1, 1), seed=0):
    """Ett moln av rök/avgaser: en volym som tunnas ut mot kanten (med brus)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radie)
    me = bpy.data.meshes.new(namn)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(namn, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = plats
    o.scale = skala
    m = bpy.data.materials.new("rök")
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    fall = nt.nodes.new("ShaderNodeMapRange")
    fall.inputs["From Min"].default_value = radie
    fall.inputs["From Max"].default_value = radie * 0.15
    nt.links.new(ln.outputs["Value"], fall.inputs["Value"])
    br = nt.nodes.new("ShaderNodeTexNoise")
    br.inputs["Scale"].default_value = 2.5 / radie
    br.inputs["Detail"].default_value = 6
    br.noise_dimensions = "4D"
    br.inputs["W"].default_value = seed
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    brr = nt.nodes.new("ShaderNodeMapRange")
    brr.inputs["From Min"].default_value = 0.4
    brr.inputs["From Max"].default_value = 0.7
    nt.links.new(br.outputs["Fac"], brr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(fall.outputs["Result"], mul.inputs[0]); nt.links.new(brr.outputs["Result"], mul.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"; mul2.inputs[1].default_value = tathet
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (*farg, 1)
    v.inputs["Anisotropy"].default_value = 0.3
    nt.links.new(mul2.outputs[0], v.inputs["Density"])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    o.data.materials.append(m)
    o["volym"] = True
    return o


def foga(objs):
    """Slår ihop nät till ett objekt (för verktyg till booleska hål). Objekten får inte ha föräldrar."""
    bm = bmesh.new()
    for o in objs:
        me = o.data.copy()
        me.transform(o.matrix_basis)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    o0 = objs[0]
    bm.to_mesh(o0.data)
    bm.free()
    o0.matrix_basis.identity()
    for o in objs[1:]:
        bpy.data.objects.remove(o)
    return o0


def snohog(F, M, namn, plats, storlek, rot_z=0.0):
    """En snöhög/snövall (tillplattat klot)."""
    o = F.klot(namn, 1.0, plats, M.sno, skala=storlek, delning=3)
    o.rotation_euler = (0, 0, rot_z)
    return o


def rita_skylt(fil, text, bredd=640, hojd=110, bg=(236, 232, 214), fg=(20, 20, 20), typsnitt=None, kant=None):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (bredd, hojd), bg)
    d = ImageDraw.Draw(im)
    ts = typsnitt or "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    s = int(hojd * 0.72)
    f = ImageFont.truetype(ts, s)
    while d.textlength(text, font=f) > bredd * 0.9:
        s -= 2
        f = ImageFont.truetype(ts, s)
    w = d.textlength(text, font=f)
    bb = d.textbbox((0, 0), text, font=f)
    d.text(((bredd - w) / 2, (hojd - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=fg)
    if kant:
        d.rectangle([2, 2, bredd - 3, hojd - 3], outline=kant, width=4)
    TEX.mkdir(parents=True, exist_ok=True)
    im.save(fil)
    return fil


# ---------------------------------------------------------------------------
#  Snabba primitiver: samma gränssnitt som F.lada/F.cylinder/F.klot men utan bpy.ops
#  (bpy.ops blir mycket långsamt när scenen har tusentals objekt). Kopplas in tillfälligt
#  under scenbygget med snabbt_bygge(F) och återställs efteråt.
# ---------------------------------------------------------------------------
import bmesh  # noqa: E402


def _nytt_obj(F, namn, bm, plats, rot, mat, forälder):
    me = bpy.data.meshes.new(namn)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(namn, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = plats
    o.rotation_euler = rot
    if mat:
        me.materials.append(mat)
    if forälder:
        o.parent = forälder
        bpy.context.view_layer.update()
        o.matrix_parent_inverse = forälder.matrix_world.inverted()
    return o


def _snabb_lada(F):
    def lada(namn, storlek, plats, mat=None, rot=(0, 0, 0), avfasning=0.005, forälder=None):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x *= storlek[0]; v.co.y *= storlek[1]; v.co.z *= storlek[2]
        o = _nytt_obj(F, namn, bm, plats, rot, mat, forälder)
        F._avfasa(o, avfasning)
        return o
    return lada


def _snabb_cylinder(F):
    def cylinder(namn, radie, hojd, plats, mat=None, rot=(0, 0, 0), sidor=32, avfasning=0.0, radie2=None, forälder=None):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sidor, radius1=radie,
                              radius2=radie if radie2 is None else radie2, depth=hojd)
        for f in bm.faces:
            f.smooth = True
        o = _nytt_obj(F, namn, bm, plats, rot, mat, forälder)
        F._avfasa(o, avfasning)
        return o
    return cylinder


def _snabb_klot(F):
    def klot(namn, radie, plats, mat=None, skala=(1, 1, 1), forälder=None, delning=3):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=delning, radius=radie)
        for f in bm.faces:
            f.smooth = True
        o = _nytt_obj(F, namn, bm, plats, (0, 0, 0), mat, None)
        o.scale = skala
        if forälder:
            o.parent = forälder
            bpy.context.view_layer.update()
            o.matrix_parent_inverse = forälder.matrix_world.inverted()
        return o
    return klot


def _snabb_koppla(F):
    def koppla(barn, foralder):
        """Som F.koppla men räknar världsmatrisen själv (ingen view_layer.update per anrop)."""
        def mw(o):
            m = o.matrix_basis.copy()
            p = o.parent
            pinv = o.matrix_parent_inverse
            if p is None:
                return m
            return mw(p) @ pinv @ m
        fm = mw(foralder)
        fi = fm.inverted()
        for b in F._lista(barn):
            bm_ = mw(b)
            b.parent = foralder
            b.matrix_parent_inverse.identity()
            b.matrix_basis = fi @ bm_
        return foralder
    return koppla


def torus(namn, R, r, plats, rot, mat, nR=32, nr=6):
    """Torus utan bpy.ops."""
    v, f = [], []
    for i in range(nR):
        a = 2 * math.pi * i / nR
        for j in range(nr):
            b = 2 * math.pi * j / nr
            v.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    for i in range(nR):
        for j in range(nr):
            i2, j2 = (i + 1) % nR, (j + 1) % nr
            f.append((i * nr + j, i2 * nr + j, i2 * nr + j2, i * nr + j2))
    me = bpy.data.meshes.new(namn)
    me.from_pydata(v, [], f)
    for pl in me.polygons:
        pl.use_smooth = True
    o = bpy.data.objects.new(namn, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = plats
    o.rotation_euler = rot
    me.materials.append(mat)
    return o


def _snabb_plan(F):
    def plan(namn, storlek, plats, mat=None, rot=(0, 0, 0)):
        sx, sy = storlek[0] / 2, storlek[1] / 2
        me = bpy.data.meshes.new(namn)
        me.from_pydata([(-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="UVMap")
        for li, (u, w) in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[li].uv = (u, w)
        o = bpy.data.objects.new(namn, me)
        bpy.context.scene.collection.objects.link(o)
        o.location = plats
        o.rotation_euler = rot
        if mat:
            me.materials.append(mat)
        return o
    return plan


class snabbt_bygge:
    """with snabbt_bygge(F): ... byter tillfälligt ut F:s primitiver mot snabbare varianter."""
    NAMN = ("lada", "cylinder", "klot", "koppla", "plan")

    def __init__(self, F):
        self.F = F

    def __enter__(self):
        F = self.F
        self.gamla = {n: getattr(F, n) for n in self.NAMN}
        F.lada = _snabb_lada(F)
        F.cylinder = _snabb_cylinder(F)
        F.klot = _snabb_klot(F)
        F.koppla = _snabb_koppla(F)
        F.plan = _snabb_plan(F)
        return F

    def __exit__(self, *a):
        for n, f in self.gamla.items():
            setattr(self.F, n, f)
        bpy.context.view_layer.update()
        return False


# ---------------------------------------------------------------------------
#  Byggdelar för gatan
# ---------------------------------------------------------------------------
def staket(F, M, namn, a, b, hojd=1.0, steg=0.125, zbas=None, spjut=True, overliggare=True):
    """Järnstaket från a till b (punkter på marken). zbas(t) kan ge markhöjden längs staketet (0..1).
    Returnerar en lista med objekt."""
    a, b = Vector(a), Vector(b)
    proto = M("staketpinne", lambda: _staketpinne(F, M))
    spets = M("staketspets", lambda: _staketspets(F, M))
    langd = (Vector((b.x, b.y, 0)) - Vector((a.x, a.y, 0))).length
    n = max(1, int(langd / steg))
    ut = []
    topp = []
    for i in range(n + 1):
        t = i / n
        p = a.lerp(b, t)
        z0 = zbas(t) if zbas else p.z
        o = kopia(proto, (p.x, p.y, z0), skala=(1, 1, hojd))
        o.name = namn + "_pinne"
        ut.append(o)
        if spjut:
            s = kopia(spets, (p.x, p.y, z0 + hojd))
            s.name = namn + "_spets"
            ut.append(s)
        topp.append(Vector((p.x, p.y, z0 + hojd - 0.06)))
    if overliggare:
        ut.append(stang(F, namn + "_ligg", topp[0], topp[-1], 0.016, M.jarn, 8))
        ut.append(stang(F, namn + "_ligg2", topp[0] - Vector((0, 0, hojd - 0.2)), topp[-1] - Vector((0, 0, hojd - 0.2)), 0.012, M.jarn, 8))
        # snö på överliggaren
        mid = (topp[0] + topp[-1]) / 2 + Vector((0, 0, 0.03))
        d = topp[-1] - topp[0]
        s = F.lada(namn + "_sno", (d.length, 0.045, 0.035), mid, M.sno, avfasning=0.015)
        s.rotation_euler = d.to_track_quat("X", "Z").to_euler()
        ut.append(s)
    return ut


def _staketpinne(F, M):
    o = F.cylinder("pinne_proto", 0.011, 1.0, (0, 0, 0.5), M.jarn, sidor=8)
    # flytta origo till foten
    me = o.data
    for v in me.vertices:
        v.co.z += 0.5
    o.location = (0, 0, -100)
    return o


def _staketspets(F, M):
    o = F.cylinder("spets_proto", 0.022, 0.09, (0, 0, -100), M.jarn, sidor=6, radie2=0.0)
    for v in o.data.vertices:
        v.co.z += 0.045
    return o


def radhus(F, M, namn, B=6.0, dorr_x=1.9, detalj=2, tand=(), nummer=None, seed=0, portik=True, hoger_trappa=True):
    """Ett georgianskt radhus i vit/krämfärgad stuckatur, byggt lokalt med fasaden i y=0 mot -Y.
    Huset går från x=-B/2 till B/2. Källargård (area) med järnstaket framför (y=-1.25..0).
    Trottoaren ligger på z=0.12. Returnerar (grupp, dict med delar)."""
    r = random.Random(seed)
    H0 = -2.4            # källargolv
    H1 = 13.6            # överkant på taklisten/parapeten
    TR = 0.12            # trottoaren
    LAND = 0.80          # entréplanet
    puts = M("puts", lambda: F.mat_puts((0.74, 0.71, 0.63), 0.18, 1.5, 0.8))
    puts2 = M("puts2", lambda: F.mat_puts((0.68, 0.65, 0.57), 0.3, 1.2, 0.85))
    sten = M("trappsten", lambda: F.mat_sten((0.5, 0.49, 0.46), 3, 0.8, 0.3))
    tak = M("skiffer", lambda: F.mat_sten((0.12, 0.12, 0.13), 6, 0.6, 0.2))
    tegel = M("skorstenstegel", lambda: F.mat_tegel((0.32, 0.2, 0.13), (0.45, 0.43, 0.4), 1.0, 0.6))
    kruka = M("kruka", lambda: F.mat_sten((0.4, 0.2, 0.12), 4, 0.8, 0.3))
    morkt = M("morkt_rum", lambda: F.mat_enkel((0.012, 0.012, 0.014), 0.35))
    delar = []
    ut = {}
    bays = [-1.9, 0.0, 1.9]

    # --- fönster: (bredd, höjd, mittz, våning)
    vaningar = [(1.15, 2.2, 2.25, 0), (1.15, 2.7, 5.75, 1), (1.12, 1.9, 9.05, 2), (1.0, 1.45, 11.6, 3)]
    hal = []
    fonsterlista = []
    for (fb, fh, fz, van) in vaningar:
        for bx in bays:
            if van == 0 and abs(bx - dorr_x) < 0.1:
                continue
            fonsterlista.append((bx, fb, fh, fz, van))
            hal.append(F.lada(namn + "_hal", (fb, 1.4, fh), (bx, 0.25, fz), avfasning=0))
    # dörrhål
    if dorr_x is not None:
        hal.append(F.lada(namn + "_dorrhal", (1.12, 1.4, 2.88), (dorr_x, 0.25, LAND + 1.44), avfasning=0))
    # källarfönster
    for bx in bays:
        if abs(bx - dorr_x) < 0.1:
            continue
        hal.append(F.lada(namn + "_kallarhal", (1.0, 1.4, 1.4), (bx, 0.25, -1.1), avfasning=0))
    fasad = F.lada(namn + "_fasad", (B, 0.5, H1 - H0), (0, 0.25, (H1 + H0) / 2), puts, avfasning=0)
    verktyg = foga(hal)
    F.subtrahera(fasad, verktyg)
    fasad.modifiers["hål"].solver = "MANIFOLD"
    delar += [fasad, verktyg]
    # pilastrar mellan husen
    for s in (-1, 1):
        delar.append(F.lada(namn + "_pilaster", (0.22, 0.08, 12.2), (s * (B / 2 - 0.11), -0.03, 0.4 + 6.1), puts2, avfasning=0.01))
    # sockel (mörkare, sotig) vid trottoaren
    delar.append(F.lada(namn + "_sockel", (B, 0.06, 0.8), (0, -0.02, 0.2), puts2, avfasning=0.005))

    # --- inre: mörka rum eller tända fönster
    for (bx, fb, fh, fz, van) in fonsterlista:
        lys = (van, bx) in tand
        if lys:
            ljf = r.choice([(1.0, 0.72, 0.42), (1.0, 0.78, 0.5), (1.0, 0.66, 0.36)])
            delar.append(F.lada(namn + "_inre", (fb + 0.8, 0.05, fh + 0.6), (bx, 1.6, fz), M(("rumljus", ljf), lambda: F.mat_ljus(ljf, 1.6)), avfasning=0))
            gard = M(("gardin", ljf), lambda: F.mat_tyg((0.5, 0.33, 0.18), 0.3))
            for s in (-1, 1):
                delar.append(F.lada(namn + "_gardin", (0.28, 0.05, fh + 0.1), (bx + s * (fb / 2 - 0.1), 0.5, fz), gard, avfasning=0.02))
            # ljus som faller ut i dimman
            if detalj >= 1:
                delar.append(F.ljus_yta(namn + "_fonsterljus", (bx, 0.6, fz), (bx, -3, fz - 1.5), (fb * 0.8, fh * 0.8), 18, ljf))
        else:
            delar.append(F.lada(namn + "_inre", (fb + 0.8, 0.05, fh + 0.6), (bx, 1.2, fz), morkt, avfasning=0))
            if detalj >= 2 and r.random() < 0.6:
                # fördragen gardin eller persienn
                gf = r.choice([(0.35, 0.33, 0.28), (0.25, 0.12, 0.08), (0.5, 0.48, 0.42)])
                delar.append(F.lada(namn + "_gardin", (fb * r.uniform(0.3, 0.5), 0.04, fh * 0.95), (bx + r.choice((-1, 1)) * fb * 0.28, 0.45, fz),
                                    M(("gardin_d", gf), lambda: F.mat_tyg(gf, 0.2)), avfasning=0.01))
        # bågar och spröjs
        if detalj >= 2:
            delar.append(F.fonster(namn + "_fonster", (bx, 0.17, fz), fb - 0.02, fh - 0.02, sprojs=(3 if van < 2 else 2, 2 if van < 3 else 1),
                                   ram=M("fonsterram", lambda: F.mat_lack((0.78, 0.76, 0.7), 0.45)),
                                   glas=M("fonsterglas", lambda: F.mat_glas((0.85, 0.9, 0.92), 0.03, 0.12)), djup=0.09))
        else:
            ram = M("fonsterram", lambda: F.mat_lack((0.78, 0.76, 0.7), 0.45))
            delar.append(F.lada(namn + "_mittpost", (fb, 0.05, 0.06), (bx, 0.17, fz), ram, avfasning=0))
            delar.append(F.lada(namn + "_lodpost", (0.05, 0.05, fh), (bx, 0.17, fz), ram, avfasning=0))
            delar.append(F.lada(namn + "_glas", (fb, 0.01, fh), (bx, 0.2, fz), M("fonsterglas", lambda: F.mat_glas((0.85, 0.9, 0.92), 0.03, 0.12)), avfasning=0))
        # omfattning, fönsterbänk och snö
        if van != 1:
            delar.append(F.lada(namn + "_bank", (fb + 0.28, 0.2, 0.09), (bx, -0.06, fz - fh / 2 - 0.045), puts, avfasning=0.01))
            delar.append(F.lada(namn + "_banksno", (fb + 0.22, 0.16, 0.05), (bx, -0.07, fz - fh / 2 + 0.02), M.sno, avfasning=0.02))
        if detalj >= 1:
            for s in (-1, 1):
                delar.append(F.lada(namn + "_omf", (0.11, 0.05, fh + 0.12), (bx + s * (fb / 2 + 0.055), -0.02, fz), puts2, avfasning=0.008))
            if van in (1, 2):
                delar.append(F.lada(namn + "_krona", (fb + 0.45, 0.24, 0.14), (bx, -0.08, fz + fh / 2 + 0.12), puts, avfasning=0.015))
                delar.append(F.lada(namn + "_kronsno", (fb + 0.4, 0.2, 0.06), (bx, -0.08, fz + fh / 2 + 0.22), M.sno, avfasning=0.025))
    # källarfönster: mörka med galler
    for bx in bays:
        if abs(bx - dorr_x) < 0.1:
            continue
        delar.append(F.lada(namn + "_kallarinre", (1.6, 0.05, 2.0), (bx, 1.0, -1.1), morkt, avfasning=0))

    # --- balkong (våning 1) och taklister
    delar.append(F.lada(namn + "_balkong", (B, 0.75, 0.2), (0, -0.37, 4.3), puts, avfasning=0.02))
    delar.append(F.lada(namn + "_balkongsno", (B, 0.66, 0.07), (0, -0.4, 4.43), M.sno, avfasning=0.03))
    if detalj >= 1:
        delar += staket(F, M, namn + "_balkongracke", (-B / 2 + 0.05, -0.68, 4.4), (B / 2 - 0.05, -0.68, 4.4), 0.85, 0.16, spjut=False)
    delar.append(F.lada(namn + "_list1", (B, 0.3, 0.16), (0, -0.12, 7.75), puts, avfasning=0.02))
    delar.append(F.lada(namn + "_list1sno", (B, 0.22, 0.05), (0, -0.14, 7.85), M.sno, avfasning=0.02))
    delar.append(F.lada(namn + "_taklist", (B, 0.75, 0.32), (0, -0.3, 12.65), puts, avfasning=0.03))
    delar.append(F.lada(namn + "_taklist2", (B, 0.45, 0.14), (0, -0.15, 12.42), puts2, avfasning=0.02))
    delar.append(F.lada(namn + "_taklistsno", (B, 0.6, 0.08), (0, -0.33, 12.84), M.sno, avfasning=0.03))
    delar.append(F.lada(namn + "_parapet", (B, 0.3, 0.75), (0, 0.15, 13.2), puts, avfasning=0.01))
    delar.append(F.lada(namn + "_parapetsno", (B, 0.34, 0.1), (0, 0.15, 13.6), M.sno, avfasning=0.04))
    # tak och skorstenar
    delar.append(F.lada(namn + "_tak", (B, 9.0, 1.6), (0, 5.0, 13.4), tak, avfasning=0))
    delar.append(F.lada(namn + "_taksno", (B, 8.8, 0.2), (0, 5.0, 14.25), M.sno, avfasning=0.05))
    for s in (-1, 1):
        sx = s * B / 2
        delar.append(F.lada(namn + "_skorsten", (0.9, 1.8, 2.4), (sx, 2.5, 15.3), tegel, avfasning=0.01))
        delar.append(F.lada(namn + "_skorstenskrona", (1.0, 1.9, 0.14), (sx, 2.5, 16.5), tegel, avfasning=0.01))
        delar.append(F.lada(namn + "_skorstenssno", (0.95, 1.85, 0.08), (sx, 2.5, 16.6), M.sno, avfasning=0.03))
        for j in range(4):
            delar.append(F.cylinder(namn + "_kruka", 0.11, 0.55, (sx + (j % 2 - 0.5) * 0.4, 2.5 + (j // 2 - 0.5) * 0.8, 16.85), kruka, radie2=0.09, sidor=12))

    # --- källargården (area): golv, stödmur och staket
    delar.append(F.lada(namn + "_areagolv", (B, 1.3, 0.2), (0, -0.62, H0 - 0.1), sten, avfasning=0))
    delar.append(F.lada(namn + "_areasno", (B, 1.2, 0.08), (0, -0.62, H0 + 0.04), M.sno, avfasning=0.02))
    delar.append(F.lada(namn + "_stodmur", (B, 0.25, TR - H0 + 0.16), (0, -1.37, (TR + H0) / 2 + 0.08), puts2, avfasning=0.01))
    delar.append(F.lada(namn + "_murkron", (B, 0.3, 0.06), (0, -1.37, TR + 0.19), sten, avfasning=0.01))
    delar.append(F.lada(namn + "_murkronsno", (B, 0.26, 0.05), (0, -1.37, TR + 0.24), M.sno, avfasning=0.02))
    # staketet på murkrönet, med öppning för entrétrappan
    zst = TR + 0.22
    if dorr_x is not None:
        gap = 0.9
        ax, bx_ = -B / 2 + 0.05, dorr_x - gap - 0.05
        cx, dx = dorr_x + gap + 0.05, B / 2 - 0.05
        if bx_ - ax > 0.3:
            delar += staket(F, M, namn + "_staket", (ax, -1.37, zst), (bx_, -1.37, zst), 1.0)
        if dx - cx > 0.3:
            delar += staket(F, M, namn + "_staket", (cx, -1.37, zst), (dx, -1.37, zst), 1.0)
    else:
        delar += staket(F, M, namn + "_staket", (-B / 2 + 0.05, -1.37, zst), (B / 2 - 0.05, -1.37, zst), 1.0)

    # --- entrén: trappa, avsats, portik, dörr med överljus
    entre = []
    if dorr_x is not None:
        dx = dorr_x
        # avsatsen över källargården
        entre.append(F.lada(namn + "_avsats", (1.8, 1.55, 0.3), (dx, -0.72, LAND - 0.15), sten, avfasning=0.01))
        entre.append(F.lada(namn + "_avsatssno", (1.7, 1.2, 0.05), (dx, -0.85, LAND + 0.02), M.sno, avfasning=0.02))
        # tre trappsteg ned till trottoaren
        for i in range(3):
            y0 = -1.5 - 0.3 * (2 - i)
            zt = TR + 0.17 * (i + 1) + (LAND - TR - 0.51) * (i + 1) / 3
            entre.append(F.lada(namn + "_steg", (1.6, 0.32, zt + 0.3), (dx, y0 - 0.15, zt / 2 - 0.15), sten, avfasning=0.012))
            # snö på stegets kanter, upptrampad i mitten
            for s in (-1, 1):
                entre.append(F.lada(namn + "_stegsno", (0.42, 0.26, 0.05), (dx + s * 0.58, y0 - 0.15, zt + 0.015), M.sno, avfasning=0.02))
        # järnräcken längs trappan (lutande) och avsatsen
        for s in (-1, 1):
            xr = dx + s * 0.85
            y_a, y_b = -2.4, -0.25
            def zb(t, y_a=y_a, y_b=y_b):
                y = y_a + (y_b - y_a) * t
                if y > -1.5:
                    return LAND
                return TR + (LAND - TR) * (y + 2.4) / 0.9
            entre += staket(F, M, namn + "_trappracke", (xr, y_a, 0), (xr, y_b, 0), 0.92, 0.12, zbas=zb, spjut=False, overliggare=False)
            # handledare: lutande del + vågrät del
            entre.append(stang(F, namn + "_handledare", (xr, -2.4, TR + 0.92), (xr, -1.5, LAND + 0.92), 0.022, M.jarn))
            entre.append(stang(F, namn + "_handledare2", (xr, -1.5, LAND + 0.92), (xr, -0.25, LAND + 0.92), 0.022, M.jarn))
            entre.append(F.cylinder(namn + "_stolpe", 0.035, 1.0, (xr, -2.4, TR + 0.5), M.jarn, sidor=12))
            entre.append(F.klot(namn + "_stolpknopp", 0.05, (xr, -2.4, TR + 1.03), M.jarn))
        # portiken: två kolonner och en överliggare med snö
        if portik:
            for s in (-1, 1):
                cxp = dx + s * 0.78
                entre.append(F.lada(namn + "_kolonnbas", (0.36, 0.36, 0.22), (cxp, -1.05, LAND + 0.11), puts, avfasning=0.02))
                entre.append(F.cylinder(namn + "_kolonn", 0.14, 2.75, (cxp, -1.05, LAND + 0.22 + 1.375), puts, radie2=0.125, sidor=24))
                entre.append(F.lada(namn + "_kapital", (0.36, 0.36, 0.16), (cxp, -1.05, LAND + 3.05), puts, avfasning=0.02))
                entre.append(F.lada(namn + "_pilaster_p", (0.3, 0.06, 2.95), (cxp, -0.03, LAND + 1.5), puts2, avfasning=0.01))
            entre.append(F.lada(namn + "_portikbalk", (1.95, 1.3, 0.42), (dx, -0.62, LAND + 3.34), puts, avfasning=0.02))
            entre.append(F.lada(namn + "_portiktak", (2.05, 1.4, 0.1), (dx, -0.65, LAND + 3.6), puts2, avfasning=0.02))
            entre.append(F.lada(namn + "_portiksno", (1.98, 1.32, 0.12), (dx, -0.66, LAND + 3.71), M.sno, avfasning=0.05))
        # dörren (svart, blank)
        svart = M("dorrsvart", lambda: F.mat_lack((0.012, 0.012, 0.014), 0.22))
        mass = M("massing", lambda: F.mat_metall((0.78, 0.58, 0.28), 0.22))
        d_g, blad = F.dorr(namn + "_dorr", (dx, 0.33, LAND), 0.98, 2.2, mat=svart, handtag=mass, karm=svart)
        entre.append(d_g)
        # överljuset: solfjäderformat, med ljus från hallen bakom
        entre.append(F.lada(namn + "_overljuspanel", (1.12, 0.05, 0.62), (dx, 0.36, LAND + 2.27 + 0.31), svart, avfasning=0))
        fl = halvskiva(namn + "_overljus", 0.5, (dx, 0.33, LAND + 2.29), M("hall", lambda: F.mat_ljus((1.0, 0.74, 0.44), 2.2)))
        entre.append(fl)
        for i in range(7):
            a = math.pi * (i + 0.5) / 7
            entre.append(F.lada(namn + "_ekrar", (0.48, 0.012, 0.012), (dx + 0.24 * math.cos(a), 0.32, LAND + 2.29 + 0.24 * math.sin(a)), svart,
                                rot=(0, -a, 0), avfasning=0))
        entre.append(torus(namn + "_overljusbage", 0.5, 0.018, (dx, 0.32, LAND + 2.29), (math.pi / 2, 0, 0), svart, 48))
        entre.append(torus(namn + "_overljusnav", 0.17, 0.012, (dx, 0.32, LAND + 2.29), (math.pi / 2, 0, 0), svart, 32))
        entre.append(F.lada(namn + "_overljuslist", (1.12, 0.06, 0.05), (dx, 0.3, LAND + 2.29), svart, avfasning=0))
        # mässingsdetaljer: brevinkast och portklapp
        entre.append(F.lada(namn + "_brevinkast", (0.28, 0.02, 0.07), (dx, 0.28, LAND + 0.95), mass, avfasning=0.006))
        entre.append(torus(namn + "_portklapp", 0.06, 0.012, (dx, 0.27, LAND + 1.42), (math.pi / 2, 0, 0), mass, 24, 8))
        if nummer:
            # en liten lykta i portikens tak lyser upp dörren och mässingssiffrorna
            entre.append(F.cylinder(namn + "_portiklykta", 0.09, 0.22, (dx, -0.7, LAND + 2.95), M("portiklykta", lambda: F.mat_ljus((1.0, 0.75, 0.45), 5)), sidor=6))
            entre.append(F.cylinder(namn + "_portiklyktkedja", 0.008, 0.3, (dx, -0.7, LAND + 3.2), M.jarn, sidor=6))
            entre.append(F.ljus_punkt(namn + "_portikljus", (dx, -0.7, LAND + 2.85), 22, (1.0, 0.72, 0.42), 0.08))
            nr = F.text(namn + "_nummer", nummer, (dx, 0.285, LAND + 1.68), 0.17, mass, djup=0.006)
            entre.append(nr)
        # hallampan bakom dörren lyser ut genom överljuset
        entre.append(F.ljus_punkt(namn + "_hallampa", (dx, 1.3, LAND + 2.4), 25, (1.0, 0.72, 0.42), 0.1))
        ut["dorr"] = d_g
    delar += entre
    g = F.grupp(namn)
    F.koppla(delar, g)
    ut["entre"] = entre
    return g, ut


def lyktstolpe(F, M, namn, plats, energi=120, hojd=3.7):
    """Gatlykta (foto.py:s) med snö på lyktans tak och armen."""
    g = F.lyktstolpe(namn, plats, hojd=hojd, energi=energi, farg=(1.0, 0.7, 0.36))
    x, y, z = plats
    d = [F.cylinder(namn + "_takhatt", 0.16, 0.06, (x, y, z + hojd + 0.62), M.sno, radie2=0.03, sidor=4),
         F.lada(namn + "_armsno", (0.55, 0.035, 0.02), (x, y, z + hojd - 0.325), M.sno, avfasning=0.008)]
    # foten: dekorativ ring
    d.append(F.cylinder(namn + "_ring", 0.13, 0.05, (x, y, z + 0.55), M.jarn, sidor=16))
    d.append(F.cylinder(namn + "_ring2", 0.08, 0.04, (x, y, z + 1.5), M.jarn, sidor=16))
    d.append(F.cylinder(namn + "_fotsno", 0.22, 0.08, (x, y, z + 0.03), M.sno, radie2=0.15, sidor=16))
    F.koppla(d, g)
    # sidorna på lyktan svagare: lyktglaset får ett ljusare material
    for o in g.children:
        if o.name.startswith(namn + "_lyktglas"):
            o.data.materials[0] = M("lyktglas", lambda: F.mat_ljus((1.0, 0.72, 0.4), 9))
    return g


def telefonkiosk(F, M, namn, plats, rot_z=0.0):
    """En röd brittisk telefonkiosk (generisk, i stil med K6): spröjsade rutor på tre sidor,
    upplysta TELEPHONE-skyltar i kronan och ett välvt tak. Fronten (dörren) mot -Y innan rot_z."""
    rod = M("kioskrod", lambda: F.mat_lack((0.52, 0.025, 0.02), 0.35))
    glas = M("kioskglas", lambda: F.mat_glas((0.8, 0.85, 0.85), 0.05, 0.25))
    skylt = TEX / "telephone.png"
    if not skylt.exists():
        rita_skylt(skylt, "TELEPHONE", 640, 96)
    skm = M("telefonskylt", lambda: mat_bild_ljus(skylt, 2.2))
    b, h = 0.92, 2.42
    d = []
    d.append(F.lada(namn + "_sockel", (b + 0.1, b + 0.1, 0.12), (0, 0, 0.06), rod, avfasning=0.01))
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.append(F.lada(namn + "_horn", (0.1, 0.1, 2.0), (sx * (b / 2 - 0.05), sy * (b / 2 - 0.05), 1.12), rod, avfasning=0.01))
    d.append(F.lada(namn + "_golv", (b - 0.1, b - 0.1, 0.05), (0, 0, 0.14), F.mat_enkel((0.1, 0.09, 0.08), 0.8), avfasning=0))
    # tre glasade sidor + baksidan (glasad också, med telefonen innanför)
    for k in range(4):
        a = k * math.pi / 2
        c, s_ = math.cos(a), math.sin(a)
        # sidans normal: rotera (0,-1)
        nx, ny = s_, -c
        tx, ty = c, s_
        def P(u, w, z):   # u längs sidan, w ut från sidan
            return (tx * u + nx * w, ty * u + ny * w, z)
        bw = b - 0.2
        # ram runt glaset
        d.append(F.lada(namn + "_underpanel", (bw, 0.06, 0.22), P(0, b / 2 - 0.04, 0.24), rod, rot=(0, 0, a), avfasning=0.008))
        d.append(F.lada(namn + "_overpanel", (bw, 0.06, 0.08), P(0, b / 2 - 0.04, 2.08), rod, rot=(0, 0, a), avfasning=0.006))
        gl = F.lada(namn + "_glas", (bw, 0.008, 1.72), P(0, b / 2 - 0.05, 1.21), glas, rot=(0, 0, a), avfasning=0)
        d.append(gl)
        # spröjs: 3 kolumner x 8 rader (mittkolumnen bredare som på K6)
        for u in (-bw / 6 - 0.03, bw / 6 + 0.03):
            d.append(F.lada(namn + "_sprojs", (0.025, 0.04, 1.72), P(u, b / 2 - 0.035, 1.21), rod, rot=(0, 0, a), avfasning=0))
        for j in range(1, 8):
            d.append(F.lada(namn + "_sprojs", (bw, 0.04, 0.022), P(0, b / 2 - 0.035, 0.35 + 1.72 * j / 8), rod, rot=(0, 0, a), avfasning=0))
        if k == 0:
            # dörrens handtag
            d.append(F.lada(namn + "_handtag", (0.03, 0.05, 0.22), P(bw / 2 - 0.06, b / 2 + 0.01, 1.05), M("kioskmetall", lambda: F.mat_metall((0.3, 0.3, 0.3), 0.4)), rot=(0, 0, a)))
        # kronan med upplyst skylt
        d.append(F.lada(namn + "_kronlist", (b + 0.04, 0.08, 0.06), P(0, b / 2 - 0.0, 2.16), rod, rot=(0, 0, a), avfasning=0.01))
        pl = F.plan(namn + "_skylt", (0.66, 0.11), P(0, b / 2 + 0.006, 2.28), skm, rot=(math.pi / 2, 0, a))
        d.append(pl)
        d.append(F.lada(namn + "_krona", (b + 0.02, 0.06, 0.2), P(0, b / 2 - 0.03, 2.28), rod, rot=(0, 0, a), avfasning=0.008))
    # välvt tak: lådor med stor avfasning + tillplattat klot
    d.append(F.lada(namn + "_taklist", (b + 0.08, b + 0.08, 0.08), (0, 0, 2.42), rod, avfasning=0.02))
    tk = F.klot(namn + "_tak", 0.5, (0, 0, 2.46), rod, skala=(1.0, 1.0, 0.32), delning=4)
    d.append(tk)
    d.append(F.klot(namn + "_taksno", 0.46, (0, 0, 2.52), M.sno, skala=(0.95, 0.95, 0.24), delning=3))
    # telefonen innanför på bakväggen
    tel = M("bakelit", lambda: F.mat_lack((0.02, 0.02, 0.02), 0.3))
    d.append(F.lada(namn + "_telefon", (0.22, 0.12, 0.3), (0, b / 2 - 0.15, 1.35), tel, avfasning=0.02))
    d.append(F.lada(namn + "_myntlada", (0.24, 0.12, 0.22), (0, b / 2 - 0.15, 1.05), M("kioskmetall", lambda: F.mat_metall((0.3, 0.3, 0.3), 0.4)), avfasning=0.01))
    d.append(F.lada(namn + "_katalog", (0.3, 0.2, 0.05), (0.15, b / 2 - 0.2, 0.85), F.mat_papper((0.6, 0.55, 0.4)), avfasning=0.01))
    # svag lampa i taket
    d.append(F.klot(namn + "_lampa", 0.05, (0, 0, 2.15), M("kiosklampa", lambda: F.mat_ljus((1.0, 0.9, 0.7), 6))))
    d.append(F.ljus_punkt(namn + "_ljus", (0, 0, 2.05), 12, (1.0, 0.85, 0.6), 0.05))
    g = F.grupp(namn)
    F.koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def taxi(F, M, namn, plats, rot_z=0.0, sno_tak=0.0, avgaser=True):
    """Svart London-taxi (rundad bil från foto.py) med tänd gul TAXI-skylt, nummerplåt och avgasrök."""
    g = F.bil(namn, (0, 0, 0), 0.0, farg=(0.012, 0.012, 0.014), lyktor=True, langd=4.4)
    d = []
    skylt = TEX / "taxi.png"
    if not skylt.exists():
        rita_skylt(skylt, "TAXI", 360, 110, bg=(255, 196, 40), fg=(15, 12, 5))
    gul = M("taxigul", lambda: mat_bild_ljus(skylt, 4.0))
    gulram = M("taxigul_ram", lambda: F.mat_ljus((1.0, 0.7, 0.15), 3.0))
    d.append(F.lada(namn + "_skyltlada", (0.17, 0.46, 0.15), (0.55, 0, 1.47), gulram, avfasning=0.02))
    for s in (-1, 1):
        d.append(F.plan(namn + "_skylt", (0.42, 0.13), (0.55 + s * 0.087, 0, 1.47), gul, rot=(math.pi / 2, 0, s * math.pi / 2)))
    d.append(F.lada(namn + "_skyltfot", (0.12, 0.3, 0.04), (0.55, 0, 1.38), F.mat_lack((0.02, 0.02, 0.02), 0.3), avfasning=0.01))
    # nummerplåt bak (svart med vita tecken som på 60-talet)
    plat = TEX / "taxiplat.png"
    if not plat.exists():
        rita_skylt(plat, "KLL 427", 400, 90, bg=(18, 18, 20), fg=(215, 215, 210), typsnitt="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")
    d.append(F.plan(namn + "_plat", (0.36, 0.08), (-2.23, 0, 0.55), M("taxiplat", lambda: F.mat_bild(plat, 0.4)), rot=(math.pi / 2, 0, -math.pi / 2)))
    # avgasrör
    d.append(F.cylinder(namn + "_avgasror", 0.025, 0.3, (-2.15, 0.5, 0.25), F.mat_metall((0.25, 0.22, 0.2), 0.5, 0.4), rot=(0, math.pi / 2, 0), sidor=12))
    for s in (-1, 1):
        d.append(F.ljus_punkt(namn + "_bakljus", (-2.35, s * 0.6, 0.72), 4, (1.0, 0.08, 0.03), 0.04))
    if sno_tak:
        d.append(F.klot(namn + "_taksno", 1.0, (-0.15, 0, 1.37), M.sno, skala=(1.0, 0.66, 0.06 * sno_tak)))
    F.koppla(d, g)
    rokdelar = []
    if avgaser:
        for i, (dx, dz, rr, t) in enumerate([(-2.45, 0.28, 0.25, 9.0), (-2.95, 0.4, 0.45, 5.0), (-3.7, 0.62, 0.7, 2.5), (-4.7, 0.95, 1.0, 1.2)]):
            o = rok(namn + "_avgaser", (dx, 0.55 + i * 0.12, dz), rr, t, (0.8, 0.8, 0.82), skala=(1.4, 1.0, 0.9), seed=i)
            rokdelar.append(o)
        F.koppla(rokdelar, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g, rokdelar


def parkerad_bil(F, M, namn, plats, rot_z, farg, sno=1.0):
    """Insnöad parkerad bil."""
    g = F.bil(namn, (0, 0, 0), 0.0, farg=farg, lyktor=False, langd=4.0)
    d = [F.klot(namn + "_taksno", 1.0, (-0.15, 0, 1.38), M.sno, skala=(1.02, 0.7, 0.1 * sno)),
         F.klot(namn + "_huvsno", 1.0, (1.35, 0, 0.93), M.sno, skala=(0.7, 0.8, 0.06 * sno)),
         F.klot(namn + "_bagsno", 1.0, (-1.6, 0, 0.93), M.sno, skala=(0.5, 0.8, 0.06 * sno))]
    F.koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def brevlada(F, M, namn, plats):
    """Röd brevlåda (pelare) med snö på hatten."""
    rod = M("kioskrod", lambda: F.mat_lack((0.52, 0.025, 0.02), 0.35))
    x, y, z = plats
    d = [F.cylinder(namn + "_fot", 0.25, 0.12, (x, y, z + 0.06), rod, sidor=32),
         F.cylinder(namn + "_kropp", 0.22, 1.2, (x, y, z + 0.7), rod, sidor=32),
         F.cylinder(namn + "_krage", 0.25, 0.08, (x, y, z + 1.32), rod, sidor=32),
         F.klot(namn + "_hatt", 0.25, (x, y, z + 1.36), rod, skala=(1, 1, 0.45)),
         F.klot(namn + "_sno", 0.23, (x, y, z + 1.43), M.sno, skala=(1, 1, 0.3)),
         F.lada(namn + "_inkast", (0.2, 0.05, 0.04), (x - 0.2, y, z + 1.12), M.jarn, rot=(0, 0, math.pi / 2), avfasning=0.005)]
    g = F.grupp(namn)
    F.koppla(d, g)
    return g


# ---------------------------------------------------------------------------
#  gata — Pimlico, tidig januarimorgon 1963
# ---------------------------------------------------------------------------
def gata(F):
    with snabbt_bygge(F):
        _gata(F)
    return {}


def _gata(F):
    M = Mat(F)
    TR = 0.12
    XL = -6.0            # vänstra fasaden (mot +X)
    XR = 9.0             # högra fasaden (mot -X)
    KL, KR = -2.5, 5.0   # trottoarkanter

    # --- mark: gata, trottoarer, kantsten, slask
    gatmat = F.mat_gata((0.06, 0.06, 0.065), vat=0.75, sno=0.22)
    F.lada("gatan", (KR - KL, 200, 0.4), ((KL + KR) / 2, 90, -0.2), gatmat, avfasning=0)
    trott = F.mat_gata((0.32, 0.31, 0.3), vat=0.25, sno=0.95)
    F.lada("trottoar_v", (KL - (XL + 1.25) + 0.02, 200, 0.5), ((KL + XL + 1.25) / 2, 90, TR - 0.25), trott, avfasning=0)
    F.lada("trottoar_h", ((XR - 1.25) - KR + 0.02, 200, 0.5), ((KR + XR - 1.25) / 2, 90, TR - 0.25), trott, avfasning=0)
    kant = F.mat_sten((0.42, 0.42, 0.41), 4, 0.7, 0.35)
    F.lada("kantsten_v", (0.22, 200, 0.3), (KL - 0.11, 90, TR - 0.145), kant, avfasning=0.02)
    F.lada("kantsten_h", (0.22, 200, 0.3), (KR + 0.11, 90, TR - 0.145), kant, avfasning=0.02)
    # slask i rännstenen: grå, våt och klumpig
    slask = F.mat_gata((0.28, 0.27, 0.25), vat=0.85, sno=0.45)
    for x0, s in ((KL, 1), (KR, -1)):
        F.lada("slask", (0.55, 200, 0.05), (x0 + s * 0.27, 90, 0.015), slask, avfasning=0.02)
    # snövallar längs kantstenen (skottad snö)
    rr = random.Random(5)
    for x0, s in ((KL, 1), (KR, -1)):
        y = -6.0
        while y < 70:
            ln = rr.uniform(0.8, 2.4)
            if rr.random() < 0.75:
                o = snohog(F, M, "snovall", (x0 + s * rr.uniform(0.12, 0.3), y + ln / 2, 0.02), (rr.uniform(0.2, 0.32), ln / 2, rr.uniform(0.08, 0.16)))
            y += ln + rr.uniform(0.0, 1.2)
    # hjulspår (mörka våta stråk) i gatan
    spar = F.mat_gata((0.035, 0.035, 0.04), vat=1.0)
    for x in (-0.6, 0.85, 2.55, 4.0):
        F.lada("hjulspar", (0.32, 200, 0.012), (x, 90, 0.004), spar, avfasning=0)

    # --- husraden till vänster (fasaden mot +X): nr 27 är hus 1
    tand_v = {0: {(2, 0.0), (0, -1.9)}, 1: {(1, -1.9), (3, 0.0)}, 2: {(2, 1.9)}, 3: {(1, 0.0), (0, 1.9)}, 4: {(2, -1.9)},
              5: {(1, 1.9)}, 6: {(0, 0.0)}, 7: {(2, 0.0)}}
    entre27 = None
    nummer = {0: "27"}
    for k in range(-1, 9):
        yc = 6.0 * k
        dorr_x = 1.9 if k % 2 == 0 else -1.9
        detalj = 2 if k <= 4 else 1
        g, ut = radhus(F, M, f"hus_v{k}", 6.0, dorr_x, detalj, tand_v.get(k, set()), nummer.get(k), seed=k)
        g.location = (XL, yc, 0)
        g.rotation_euler = (0, 0, math.pi / 2)
        if k == 0:
            entre27 = ut
    # --- husraden till höger (mot -X), längre bort
    tand_h = {2: {(1, 0.0)}, 3: {(2, -1.9), (0, 1.9)}, 4: {(1, 1.9)}, 5: {(3, 0.0), (0, -1.9)}, 6: {(2, 1.9)}, 7: {(1, -1.9)}}
    for k in range(2, 13):
        yc = 6.0 * k
        dorr_x = 1.9 if k % 2 == 0 else -1.9
        g, ut = radhus(F, M, f"hus_h{k}", 6.0, dorr_x, 1 if k < 6 else 0, tand_h.get(k, set()), None, seed=100 + k)
        g.location = (XR, yc, 0)
        g.rotation_euler = (0, 0, -math.pi / 2)
    # gatan fortsätter: enkla husblock långt bort i dimman
    puts = M("puts", lambda: F.mat_puts((0.74, 0.71, 0.63), 0.18, 1.5, 0.8))
    for side, x in ((-1, XL - 4), (1, XR + 4)):
        F.lada("fjarran_hus", (8, 120, 15), (x, 120, 7.4), puts, avfasning=0)
    F.lada("tvarhus", (40, 6, 18), (0, 170, 9), puts, avfasning=0)

    # klickytan för ytterdörren: dörren, överljuset, trappan och räcket
    entre_obj = [o for o in entre27["entre"] if not any(t in o.name for t in ("kolonn", "kapital", "portik", "pilaster_p", "hallampa"))]
    for o in entre_obj:
        F.yta(o, "utgang:in")

    # --- gatlyktor: den klickbara nära dörren, fler som försvinner i dimman
    lykta = lyktstolpe(F, M, "lyktstolpe", (KL - 0.4, 3.6, TR), energi=140)
    F.yta(lykta, "lyktstolpe")
    for i, (x, y) in enumerate([(KL - 0.4, 25.2), (KL - 0.4, 43.2), (KL - 0.4, 61.2), (KR + 0.4, 2.0), (KR + 0.4, 34.0), (KR + 0.4, 52.0), (KR + 0.4, 70.0)]):
        lyktstolpe(F, M, f"lykta{i}", (x, y, TR), energi=110)

    # --- telefonkiosken på andra sidan gatan
    kiosk = telefonkiosk(F, M, "telefonkiosk", (KR + 0.75, 19.5, TR), rot_z=-math.pi / 2 + 0.25)
    F.yta(kiosk, "telefonkiosk")
    snohog(F, M, "kiosksno", (KR + 0.75, 18.6, TR), (0.5, 0.25, 0.08))

    # --- taxin vid trottoarkanten, på väg bort från oss, med avgasrök
    tx, rokdelar = taxi(F, M, "taxi", (KL + 0.95, 12.5, 0), rot_z=math.pi / 2, sno_tak=0.3)
    F.yta(tx, "taxi")
    for o in rokdelar:
        F.kartdold(o)

    # --- parkerade, insnöade bilar och en brevlåda
    parkerad_bil(F, M, "bil_p1", (KR - 0.95, 28.0, 0), math.pi / 2, (0.18, 0.2, 0.22), 1.0)
    parkerad_bil(F, M, "bil_p2", (KL + 0.95, 31.0, 0), math.pi / 2, (0.25, 0.22, 0.17), 1.2)
    parkerad_bil(F, M, "bil_p3", (KR - 0.95, 45.0, 0), -math.pi / 2, (0.1, 0.12, 0.1), 1.0)
    brevlada(F, M, "brevlada", (KR + 0.45, 11.5, TR))

    # --- ljus och atmosfär: blå gryning, frusen dimma
    F.varld((0.24, 0.31, 0.46), 0.9)
    F.ljus_yta("gryning", (2, 150, 14), (0, 0, 2), (60, 20), 60000, (0.62, 0.72, 1.0))
    F.ljus_sol("himmelsljus", (0.3, 0.5, -1), 0.25, (0.65, 0.75, 1.0), 20)
    F.dimma((70, 220, 30), (1, 95, 14.8), 0.045, (0.8, 0.84, 0.92), anisotropi=0.35, brus=0.35)

    F.kamera((1.4, -6.0, 1.62), (-3.2, 10.0, 2.55), 24)
    F.exponering(0.75)
    return {}


# ---------------------------------------------------------------------------
#  park — St James's Park, förmiddag i frusen dimma
# ---------------------------------------------------------------------------
def mat_is(F):
    """Frusen sjö: grå-blå blank is med sprickor och snöfläckar."""
    m, nt, p = F._mat("is")
    v = F._koord(nt, 1.0)
    n = F._brus(nt, v, 0.35, 6, 0.6)
    bas = F._ramp(nt, n.outputs["Fac"], [(0.3, (0.16, 0.19, 0.22)), (0.7, (0.3, 0.34, 0.38))])
    # sprickor
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 0.6
    nt.links.new(v, vo.inputs["Vector"])
    spr = F._ramp(nt, vo.outputs["Distance"], [(0.0, (0.55, 0.6, 0.64)), (0.012, (1, 1, 1))])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 0.6
    nt.links.new(bas.outputs["Color"], mul.inputs[6]); nt.links.new(spr.outputs["Color"], mul.inputs[7])
    # snöfläckar (driven snö)
    sn = F._brus(nt, F._koord(nt, 1.0), 0.18, 8, 0.7)
    snr = F._ramp(nt, sn.outputs["Fac"], [(0.5, (0, 0, 0)), (0.6, (1, 1, 1))])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(snr.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(mul.outputs[2], mix.inputs[6]); mix.inputs[7].default_value = (0.78, 0.8, 0.84, 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    gr = F._ramp(nt, sn.outputs["Fac"], [(0.5, (0.06,) * 3), (0.6, (0.7,) * 3)])
    nt.links.new(gr.outputs["Color"], p.inputs["Roughness"])
    return m


def mat_snomark(F):
    """Snötäckt gräsmatta där lite gräs sticker upp."""
    m, nt, p = F._mat("snömark")
    v = F._koord(nt, 1.0)
    n = F._brus(nt, v, 0.8, 8, 0.65)
    r = F._ramp(nt, n.outputs["Fac"], [(0.28, (0.12, 0.13, 0.09)), (0.4, (0.8, 0.82, 0.86))])
    nt.links.new(r.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.75
    F._in(p, "Subsurface Weight", "Subsurface").default_value = 0.1
    f = F._brus(nt, v, 6, 6)
    F._bump(nt, p, f.outputs["Fac"], 0.3, 0.05)
    return m


def fagel(F, M, namn, plats, rot_z, farg, storlek=1.0, huvudfarg=None):
    """En enkel fågel (anka/duva): kropp, huvud och näbb."""
    k = storlek
    x, y, z = plats
    c, s_ = math.cos(rot_z), math.sin(rot_z)
    m = M(("fagel", farg), lambda: F.mat_tyg(farg, 0.3, 300))
    hm = M(("fagelhuvud", huvudfarg or farg), lambda: F.mat_tyg(huvudfarg or farg, 0.3, 300))
    nab = M("nabb", lambda: F.mat_enkel((0.55, 0.38, 0.1), 0.5))
    d = [F.klot(namn + "_kropp", 0.1 * k, (x, y, z + 0.08 * k), m, skala=(1.7, 1.0, 0.85))]
    d[0].rotation_euler = (0, 0, rot_z)
    hx, hy = x + c * 0.15 * k, y + s_ * 0.15 * k
    d.append(F.klot(namn + "_huvud", 0.05 * k, (hx, hy, z + 0.2 * k), hm))
    d.append(F.klot(namn + "_nabb", 0.022 * k, (hx + c * 0.05 * k, hy + s_ * 0.05 * k, z + 0.19 * k), nab, skala=(1.5, 0.8, 0.5)))
    d[-1].rotation_euler = (0, 0, rot_z)
    d.append(F.klot(namn + "_stjart", 0.04 * k, (x - c * 0.16 * k, y - s_ * 0.16 * k, z + 0.11 * k), m, skala=(1.5, 1.0, 0.6)))
    g = F.grupp(namn)
    F.koppla(d, g)
    return g


def park(F):
    with snabbt_bygge(F):
        _park(F)
    return {}


def _park(F):
    M = Mat(F)
    # --- marken: snötäckt gräs, grusväg, sjön
    LX, LY = 1.4, 3.0     # sjöns västra och södra kant
    smark = mat_snomark(F)
    F.lada("mark_v", (150 + LX, 300, 0.4), ((LX - 150) / 2, 100, -0.2), smark, avfasning=0)
    F.lada("mark_s", (150, 60, 0.4), (LX + 75, LY - 30, -0.2), smark, avfasning=0)
    F.lada("mark_n", (150, 150, 0.4), (LX + 75, 25 + 75, -0.2), smark, avfasning=0)
    grus = F.mat_gata((0.3, 0.27, 0.22), vat=0.25, sno=0.7)
    # grusvägen svänger lätt: ett band genom punkterna
    vag = [(-1.9, -6), (-1.5, 4), (-1.9, 12), (-2.9, 20), (-3.8, 30), (-4.2, 50)]
    pts = [Vector((x, y, 0.012)) for x, y in vag]
    vv, ff = [], []
    for i, pt in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        nrm = Vector((d.y, -d.x, 0)) * 1.5
        vv += [tuple(pt - nrm), tuple(pt + nrm)]
        if i:
            ff.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    me = bpy.data.meshes.new("grusvag")
    me.from_pydata(vv, [], ff)
    me.materials.append(grus)
    gv = bpy.data.objects.new("grusvag", me)
    bpy.context.scene.collection.objects.link(gv)
    # sjön: isen ligger lite lägre, med stenkant
    F.lada("sjon_grop", (80, 22, 0.3), (LX + 40, 14, -0.42), F.mat_sten((0.2, 0.2, 0.2)), avfasning=0)
    sjo = F.lada("sjon", (80, 22, 0.05), (LX + 40, 14, -0.2), mat_is(F), avfasning=0)
    F.yta(sjo, "sjon")
    kant = F.mat_sten((0.42, 0.41, 0.38), 5, 0.8, 0.35)
    F.lada("sjokant", (0.25, 22, 0.22), (LX, 14, -0.07), kant, avfasning=0.03)
    F.lada("sjokantsno", (0.22, 22, 0.05), (LX, 14, 0.06), M.sno, avfasning=0.02)
    F.lada("sjokant2", (80, 0.25, 0.22), (LX + 40, 3.0, -0.07), kant, avfasning=0.03)
    F.lada("sjokant2sno", (80, 0.22, 0.05), (LX + 40, 3.0, 0.06), M.sno, avfasning=0.02)
    # en liten ö med träd långt ut i sjön
    F.klot("on", 1.0, (16, 18, -0.3), smark, skala=(5, 3, 0.8))
    F.lada("sjokant3", (80, 0.25, 0.22), (LX + 40, 25.0, -0.07), kant, avfasning=0.03)
    F.lada("sjokant3sno", (80, 0.22, 0.05), (LX + 40, 25.0, 0.06), M.sno, avfasning=0.02)
    # snödrivor på isen nära kanten
    rr = random.Random(11)
    for i in range(14):
        snohog(F, M, "isdriva", (LX + rr.uniform(0.3, 1.2), rr.uniform(4, 24), -0.18), (rr.uniform(0.3, 0.7), rr.uniform(0.8, 2.4), 0.06))

    # --- bänken vid sjön, något snett mot kameran
    BX, BY, BR = 0.75, 6.9, math.radians(97)
    bank_g = F.bank("bank", (BX, BY, 0), rot_z=BR, langd=1.9)
    # snö på bänkens ändar och ryggstödets överkant (avborstad där Merrion sitter)
    cb, sb = math.cos(BR), math.sin(BR)
    def L(u, w, z):     # bänkens lokala (u längs, w framåt-bakåt) -> världen
        return (BX + cb * u - sb * w, BY + sb * u + cb * w, z)
    bs = [F.lada("banksno", (0.5, 0.42, 0.04), L(-0.62, -0.04, 0.485), M.sno, rot=(0, 0, BR), avfasning=0.015),
          F.lada("banksno", (0.35, 0.3, 0.035), L(0.75, -0.08, 0.485), M.sno, rot=(0, 0, BR), avfasning=0.015),
          F.lada("banksno", (1.2, 0.05, 0.03), L(-0.3, 0.28, 0.92), M.sno, rot=(-0.25, 0, BR), avfasning=0.01)]
    F.koppla(bs, bank_g)
    F.yta(bank_g, "bank")
    # papperskorg bredvid bänken
    korg = [F.cylinder("korg", 0.2, 0.7, L(1.25, 0.1, 0.35), M.jarn, sidor=20),
            F.cylinder("korgsno", 0.19, 0.04, L(1.25, 0.1, 0.72), M.sno, sidor=20)]

    # --- Merrion på bänken (LAGER): grå rock, mörk halsduk, grå filthatt, glasögon, tidning
    mx = 0.25
    mer = F.figur("merrion", L(mx, -0.02, 0.0), rot_z=BR, hojd=1.76, rock=(0.24, 0.24, 0.25), hatt=True,
                  hattfarg=(0.2, 0.2, 0.21), hud=(0.6, 0.45, 0.38), har=(0.55, 0.55, 0.55), sitter=True,
                  scarf=(0.05, 0.05, 0.07), armar="fram", glasogon=True, handskar=True, byxor=(0.12, 0.12, 0.13),
                  huvudvridning=-0.15)
    tid = F.grupp("merrion_tidning")
    pap = F.mat_papper((0.74, 0.72, 0.66))
    td = [F.lada("tidning1", (0.36, 0.012, 0.27), (0, 0, 0), pap, avfasning=0.002),
          F.lada("tidning2", (0.34, 0.012, 0.26), (0.01, 0.012, 0.005), pap, rot=(0, 0.03, 0), avfasning=0.002)]
    F.koppla(td, tid)
    tid.location = L(mx, -0.47, 0.8)
    tid.rotation_euler = (0.55, 0, BR)
    F.koppla([tid], mer)
    F.yta(mer, "merrion")
    F.lager(mer, "merrion")

    # --- kala träd som försvinner i dimman
    tradmat = F.mat_tra((0.045, 0.04, 0.035), 3, 0.9)
    trad = [(-6.5, 9, 11, 1), (-8.5, 19, 13, 2), (-0.5, 23.5, 12, 3), (-9, 30, 14, 4), (-4, 40, 12, 5), (12, 46, 14, 6),
            (15.5, 18, 9, 7), (17.5, 18.6, 11, 8), (-14, 16, 13, 9), (7, 60, 15, 10), (-12, 55, 14, 11), (-7.5, 0.5, 12, 12)]
    for (x, y, h, sd) in trad:
        F.tradgren(f"trad{sd}", (x, y, 0), hojd=h, mat=tradmat, seed=sd)

    # --- svarta gjutjärnslyktor längs vägen (tända svagt i dimman)
    for i, (x, y) in enumerate([(-3.4, 3.5), (-0.9, 16.5), (-5.2, 31), (-5.6, 46)]):
        lyktstolpe(F, M, f"parklykta{i}", (x, y, 0.0), energi=40, hojd=3.4)

    # --- The Mall i bakgrunden: väg, kantsten och taxin som väntar
    MY = 27.0
    F.lada("the_mall", (200, 9, 0.06), (0, MY + 3, 0.02), F.mat_gata((0.08, 0.07, 0.065), vat=0.6, sno=0.3), avfasning=0)
    F.lada("mall_kant", (200, 0.2, 0.15), (0, MY - 1.45, 0.07), kant, avfasning=0.02)
    tx, rokdelar = taxi(F, M, "taxi", (-6.0, MY + 0.6, 0), rot_z=math.pi - 0.08, sno_tak=0.2)
    F.yta(tx, "taxi")
    for o in rokdelar:
        F.kartdold(o)
    for i, x in enumerate([-24, 6, 30]):
        lyktstolpe(F, M, f"mall_lykta{i}", (x, MY - 1.0, 0.0), energi=60, hojd=3.8)

    # --- fåglar: ankor på isen, duvor på vägen
    for i, (x, y, r_) in enumerate([(3.0, 8.6, 0.4), (3.7, 9.3, 2.2), (4.6, 8.4, 1.0), (6.0, 11.0, -0.5), (2.6, 11.6, 3.0)]):
        fagel(F, M, f"anka{i}", (x, y, -0.18), r_, (0.16, 0.13, 0.1), 1.2, (0.05, 0.16, 0.08) if i % 2 == 0 else None)
    for i, (x, y, r_) in enumerate([(-1.0, 4.4, 1.2), (-0.5, 5.0, -2.0), (-1.5, 5.6, 0.3)]):
        fagel(F, M, f"duva{i}", (x, y, 0.03), r_, (0.22, 0.23, 0.26), 0.75, (0.16, 0.18, 0.2))

    # --- byggnader långt bort i dimman (Whitehall/Horse Guards-liknande silhuetter)
    sten = F.mat_sten((0.55, 0.55, 0.53), 1, 0.9, 0.2)
    for (x, y, b, h) in [(30, 95, 40, 18), (-10, 110, 30, 22), (60, 80, 25, 15), (-45, 100, 30, 16)]:
        F.lada("silhuett", (b, 10, h), (x, y, h / 2), sten, avfasning=0)
    F.lada("torn", (6, 6, 10), (-10, 110, 27), sten, avfasning=0)
    F.klot("kupol", 3.2, (-10, 110, 32.5), sten, skala=(1, 1, 1.2))
    F.lada("torn2", (4, 4, 14), (35, 95, 25), sten, avfasning=0)
    F.cylinder("spira", 2.0, 6, (35, 95, 35), sten, radie2=0.1, sidor=4)

    # --- ljus: grå förmiddag, ljuset kommer diffust ovanifrån genom dimman
    F.varld((0.55, 0.6, 0.68), 1.1)
    F.ljus_sol("dis_sol", (0.6, 0.8, -0.6), 1.2, (0.95, 0.92, 0.88), 25)
    F.dimma((160, 220, 40), (0, 90, 19.8), 0.05, (0.85, 0.87, 0.9), anisotropi=0.4, brus=0.3)

    F.kamera((-0.7, 1.3, 1.6), (1.9, 12.0, 1.15), 30)
    F.exponering(0.0)


SCENER = {"gata": gata, "park": park}
