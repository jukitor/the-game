"""Scener: Kesslers antikvariat (Cecil Court) och Brompton-kyrkogården."""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

HAR = Path(__file__).resolve().parent
TEX = HAR / "texturer"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"


# ---------------------------------------------------------------------------
#  Hjälpfunktioner
# ---------------------------------------------------------------------------
def _typsnitt(fil):
    return fil if Path(fil).exists() else None


def taxi(F, namn, plats, rot_z=0.0, lyktor=True):
    """Svart London-taxi: rundad svart bil med gul upplyst TAXI-skylt på taket."""
    g = F.bil(namn, (0, 0, 0), 0.0, farg=(0.012, 0.012, 0.014), lyktor=lyktor, langd=4.4)
    gul = F.mat_ljus((1.0, 0.62, 0.1), 2.2)
    svart = F.mat_enkel((0.01, 0.01, 0.01), 0.6)
    skylt = F.lada(namn + "_taxiskylt", (0.22, 0.42, 0.14), (-0.15, 0, 1.47), gul, avfasning=0.02)
    fot = F.lada(namn + "_skyltfot", (0.26, 0.46, 0.03), (-0.15, 0, 1.39), svart, avfasning=0.01)
    delar = [skylt, fot]
    for s in (-1, 1):
        t = F.text(namn + "_taxitext", "TAXI", (-0.15 + s * 0.112, 0, 1.47), 0.085, svart,
                   rot=(math.pi / 2, 0, s * math.pi / 2), djup=0.002, typsnitt=_typsnitt(SERIF))
        delar.append(t)
    delar.append(F.ljus_punkt(namn + "_skyltljus", (-0.15, 0, 1.62), 3, (1, 0.75, 0.3), 0.1))
    F.koppla(delar, g)
    # registreringsskylt och stötfångarens skugga
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def _alfa_mat(namn="osynlig"):
    """Helt genomskinligt material: syns inte i bilden men i klickkartan (generösare klickyta)."""
    m = bpy.data.materials.new(namn)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    t = nt.nodes.new("ShaderNodeBsdfTransparent")
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(t.outputs[0], o.inputs["Surface"])
    return m


def _osynlig(o):
    for attr in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        if hasattr(o, attr):
            setattr(o, attr, False)
    return o


def _karta_textur():
    """Gammal karta på pergament (PIL) till glasmontern."""
    from PIL import Image, ImageDraw, ImageFilter
    TEX.mkdir(parents=True, exist_ok=True)
    fil = TEX / "d_karta.png"
    if fil.exists():
        return fil
    r = random.Random(4)
    im = Image.new("RGB", (512, 384), (196, 172, 120))
    d = ImageDraw.Draw(im)
    for _ in range(4000):
        x, y = r.randint(0, 511), r.randint(0, 383)
        c = r.randint(150, 205)
        d.point((x, y), fill=(c, int(c * 0.86), int(c * 0.6)))
    # kustlinje
    pts = []
    x, y = 40, 60
    for i in range(60):
        x += r.randint(2, 9); y += r.randint(-8, 10)
        pts.append((x, max(30, min(350, y))))
    d.line(pts, fill=(90, 62, 35), width=3)
    for i in range(1, 6):
        d.line([(0, i * 64), (512, i * 64)], fill=(150, 120, 80), width=1)
        d.line([(i * 85, 0), (i * 85, 384)], fill=(150, 120, 80), width=1)
    for _ in range(12):
        cx, cy = r.randint(60, 480), r.randint(60, 340)
        d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=(110, 40, 30))
    d.rectangle((8, 8, 503, 375), outline=(90, 62, 35), width=4)
    d.rectangle((300, 300, 490, 365), outline=(90, 62, 35), width=2)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(fil)
    return fil


def _bokstapel(F, namn, plats, antal, rot=0.0, seed=0):
    r = random.Random(seed)
    n = Nat()
    z = 0.0
    bm = bokmaterial(F)
    for i in range(antal):
        b = r.uniform(0.16, 0.26); dj = r.uniform(0.22, 0.34); t = r.uniform(0.025, 0.06)
        n.lada((b, dj, t), (r.uniform(-0.02, 0.02), r.uniform(-0.02, 0.02), z + t / 2), r.choice(bm), rot=(0, 0, r.uniform(-0.25, 0.25)))
        z += t
    g = n.bygg(namn, 0.003)
    g.location = plats
    g.rotation_euler = (0, 0, rot)
    return g


def _sten_figur(F, obj, mat):
    """Byter material på alla mesh-barn (gör en figur till en stenstaty)."""
    def gå(o):
        if o.type in ("MESH", "CURVE"):
            o.data.materials.clear()
            o.data.materials.append(mat)
        for b in o.children:
            gå(b)
    gå(obj)



# ---------------------------------------------------------------------------
#  Snabb geometri: många lådor/cylindrar i ett enda nät (bpy.ops blir långsamt med tusentals objekt)
# ---------------------------------------------------------------------------
from mathutils import Matrix, Euler


class Nat:
    def __init__(self):
        self.v = []; self.f = []; self.fm = []; self.mats = []

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def lada(self, storlek, plats, mat, rot=(0, 0, 0)):
        M = Matrix.Translation(Vector(plats)) @ Euler(rot).to_matrix().to_4x4()
        sx, sy, sz = (x / 2 for x in storlek)
        b = len(self.v)
        for x in (-sx, sx):
            for y in (-sy, sy):
                for z in (-sz, sz):
                    self.v.append(tuple(M @ Vector((x, y, z))))
        mi = self._mi(mat)
        for q in [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]:
            self.f.append(tuple(b + i for i in q)); self.fm.append(mi)

    def cyl(self, r1, r2, h, plats, mat, rot=(0, 0, 0), sidor=8, matris=None):
        M = matris if matris is not None else Matrix.Translation(Vector(plats)) @ Euler(rot).to_matrix().to_4x4()
        b = len(self.v)
        for z, r in ((-h / 2, r1), (h / 2, r2)):
            for i in range(sidor):
                a = 2 * math.pi * i / sidor
                self.v.append(tuple(M @ Vector((r * math.cos(a), r * math.sin(a), z))))
        mi = self._mi(mat)
        for i in range(sidor):
            j = (i + 1) % sidor
            self.f.append((b + i, b + j, b + sidor + j, b + sidor + i)); self.fm.append(mi)
        self.f.append(tuple(b + i for i in reversed(range(sidor)))); self.fm.append(mi)
        self.f.append(tuple(b + sidor + i for i in range(sidor))); self.fm.append(mi)

    def bygg(self, namn, avfasning=0.0, jamn=False):
        me = bpy.data.meshes.new(namn)
        me.from_pydata(self.v, [], self.f)
        for i, pol in enumerate(me.polygons):
            pol.material_index = self.fm[i]
            pol.use_smooth = jamn
        for m in self.mats:
            me.materials.append(m)
        o = bpy.data.objects.new(namn, me)
        bpy.context.scene.collection.objects.link(o)
        if avfasning:
            b = o.modifiers.new("avfasning", "BEVEL"); b.width = avfasning; b.segments = 1; b.limit_method = "ANGLE"
        return o


_bokmat = []


def bokmaterial(F):
    if not _bokmat:
        farger = [(0.25, 0.05, 0.04), (0.06, 0.12, 0.08), (0.05, 0.06, 0.15), (0.35, 0.28, 0.16), (0.12, 0.08, 0.05),
                  (0.4, 0.33, 0.22), (0.1, 0.1, 0.1), (0.3, 0.15, 0.05), (0.18, 0.04, 0.06), (0.5, 0.42, 0.3),
                  (0.08, 0.15, 0.14), (0.22, 0.16, 0.1)]
        for i, c in enumerate(farger):
            _bokmat.append(F.mat_lader(c, 0.5) if i % 2 else F.mat_tyg(c, 0.2, 300))
    return _bokmat


def snabb_bokhylla(F, namn, plats, bredd=1.2, hojd=2.0, djup=0.3, hyllor=5, rot_z=0.0, tra=None, fyllnad=0.85, seed=0):
    """Som F.bokhylla men allt i två nät (stomme + böcker). Framsidan mot -Y innan rot_z."""
    r = random.Random(seed)
    bm = bokmaterial(F)
    tra = tra or F.mat_tra((0.18, 0.09, 0.04), 2, 0.45)
    st = Nat(); bk = Nat()
    t = 0.025
    st.lada((t, djup, hojd), (-bredd / 2, 0, hojd / 2), tra)
    st.lada((t, djup, hojd), (bredd / 2, 0, hojd / 2), tra)
    st.lada((bredd, 0.01, hojd), (0, djup / 2 - 0.005, hojd / 2), tra)
    st.lada((bredd + 0.06, djup + 0.04, 0.04), (0, -0.01, hojd + 0.02), tra)
    st.lada((bredd, 0.03, 0.08), (0, -djup / 2, 0.04), tra)
    fack = hojd / hyllor
    for i in range(hyllor + 1):
        z = i * fack if i else 0.06
        st.lada((bredd, djup, t), (0, 0, z), tra)
        if i == hyllor:
            break
        x = -bredd / 2 + t
        while x < bredd / 2 - 0.05:
            if r.random() > fyllnad:
                x += r.uniform(0.04, 0.12); continue
            bt = r.uniform(0.018, 0.05); bh = r.uniform(0.17, min(0.32, fack - 0.04)); bd = r.uniform(0.13, djup - 0.04)
            if x + bt > bredd / 2 - t:
                break
            lut = 0.0
            if r.random() < 0.06 and x + bh < bredd / 2 - t:
                # en bok som lutar
                lut = r.uniform(0.15, 0.35)
            bk.lada((bt, bd, bh), (x + bt / 2 + math.sin(lut) * bh / 2, -djup / 2 + bd / 2 + 0.01 + r.uniform(0, 0.03),
                                   z + t / 2 + bh / 2 * math.cos(lut)), r.choice(bm), rot=(0, lut, 0))
            x += bt + r.uniform(0.0, 0.004) + math.sin(lut) * bh
    g = F.grupp(namn)
    so = st.bygg(namn + "_stomme", 0.004); bo = bk.bygg(namn + "_bocker", 0.003)
    so.parent = g; bo.parent = g
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def snabbt_trad(F, namn, plats, hojd=8.0, mat=None, seed=0):
    """Kalt träd i ett nät (som F.tradgren)."""
    r = random.Random(seed)
    mat = mat or F.mat_tra((0.05, 0.045, 0.04), 3, 0.9)
    n = Nat()

    def gren(start, rikt, langd, radie, niva):
        slut = start + rikt * langd
        M = Matrix.Translation((start + slut) / 2) @ rikt.to_track_quat("Z", "Y").to_matrix().to_4x4()
        n.cyl(radie, radie * 0.7, langd, None, mat, sidor=7 if niva < 2 else 5, matris=M)
        if niva >= 5 or radie < 0.008:
            return
        for _ in range(r.randint(2, 3)):
            nr = (rikt + Vector((r.uniform(-0.9, 0.9), r.uniform(-0.9, 0.9), r.uniform(-0.1, 0.6)))).normalized()
            gren(slut, nr, langd * r.uniform(0.55, 0.75), radie * 0.62, niva + 1)

    gren(Vector((0, 0, 0)), Vector((0, 0, 1)), hojd * 0.35, 0.18 * hojd / 8, 0)
    o = n.bygg(namn, jamn=True)
    o.location = plats
    return o

# ---------------------------------------------------------------------------
#  Kesslers antikvariat
# ---------------------------------------------------------------------------
def bokhandel(F):
    """Kesslers antikvariat i Cecil Court, en januarieftermiddag 1963."""
    _bokmat.clear()
    B, D, H = 5.6, 6.0, 3.1
    golv = F.mat_golvplank((0.13, 0.07, 0.035), 0.11, 0.5)
    vagg = F.mat_puts((0.36, 0.30, 0.22), 0.35)
    tak = F.mat_puts((0.45, 0.42, 0.34), 0.35)
    r = F.rum(B, D, H, golv, vagg, tak=tak, utan=("fram",), listmat=F.mat_tra((0.12, 0.06, 0.03), 2, 0.4))
    mork = F.mat_tra((0.10, 0.05, 0.022), 2, 0.3)
    hylltra = F.mat_tra((0.14, 0.075, 0.035), 2, 0.45)

    # --- skyltfönstret i bakväggen (mot gränden) ---
    fx, fb, fz, fh = -0.2, 2.6, 1.5, 2.2
    F.hal(r["vagg_bak"], (fx, D, fz), (fb, 0.5, fh))
    ram = F.mat_lack((0.07, 0.09, 0.07), 0.4)
    fon = F.fonster("skyltfonster", (fx, D - 0.02, fz), fb, fh, ram=ram, glas=F.mat_glas(smuts=0.04), sprojs=(4, 2), djup=0.1)
    F.lada("fonsterbank", (fb + 0.1, 0.5, 0.06), (fx, D - 0.3, fz - fh / 2 - 0.03), mork, avfasning=0.01)
    F.lada("fonsterbank_front", (fb + 0.1, 0.04, 0.36), (fx, D - 0.55, 0.18), mork, avfasning=0.005)
    # guldtext baklänges på glaset (sedd inifrån)
    guld = F.mat_metall((0.9, 0.65, 0.25), 0.25)
    for txt, z, st in [("KESSLER", fz + 0.55, 0.26), ("ANTIQUARIAN  BOOKS", fz + 0.28, 0.12)]:
        t = F.text("fonstertext", txt, (fx, D - 0.045, z), st, guld, djup=0.001, typsnitt=_typsnitt(SERIF))
        t.scale = (-1, 1, 1)
    t = F.text("fonstertext_punkt", "·", (fx, D - 0.045, fz + 0.39), 0.2, guld, djup=0.001)
    # böcker uppställda i skyltfönstret
    for x in (fx - 1.05, fx - 0.8, fx + 1.0):
        b = F.bok("skyltbok", (x, D - 0.3, fz - fh / 2 + 0.15), (0.2, 0.03, 0.26), lutning=-0.25)
    F.lada("skylt_stall", (0.3, 0.2, 0.12), (fx + 0.75, D - 0.25, fz - fh / 2 + 0.15), mork, avfasning=0.01)

    # dörren (glasad) till höger om fönstret
    dx = 2.05
    F.hal(r["vagg_bak"], (dx, D, 1.06), (0.95, 0.5, 2.12))
    dg, blad = F.dorr("dorr", (dx, D - 0.03, 0), 0.88, 2.08, mat=F.mat_lack((0.07, 0.09, 0.07), 0.35))
    F.lada("dorrglas", (0.6, 0.06, 0.9), (dx, D - 0.03, 1.5), F.mat_glas(smuts=0.2), avfasning=0)
    F.kartdold(bpy.data.objects["dorrglas"])
    klocka = F.klot("dorrklocka", 0.04, (dx + 0.3, D - 0.12, 2.18), F.mat_metall((0.8, 0.6, 0.3), 0.25))

    # --- gränden utanför ---
    ute = 6.0
    F.lada("grand", (30, 14, 0.2), (0, D + 7, -0.12), F.mat_gata((0.08, 0.08, 0.085), 0.7, kullersten=True, sno=0.25), avfasning=0)
    F.lada("trottoar", (30, 1.4, 0.15), (0, D + 0.7, -0.05), F.mat_sten((0.4, 0.4, 0.4), 2, 0.8, 0.4), avfasning=0.01)
    F.lada("trottoar_sno", (30, 0.3, 0.03), (0, D + 1.3, 0.04), F.mat_sno(), avfasning=0.01)
    mitt = F.mat_tegel((0.32, 0.2, 0.13), (0.45, 0.43, 0.4), 1.0, 0.55)
    F.lada("huset_mittemot", (30, 1, 14), (0, D + ute, 6), mitt, avfasning=0)
    for i in range(6):
        x = -7 + i * 2.8
        ljust = i in (1, 3, 4)
        F.lada("butik_mittemot", (2.0, 0.12, 2.0), (x, D + ute - 0.5, 1.5),
               F.mat_ljus((1, 0.78, 0.48), 1.6) if ljust else F.mat_enkel((0.03, 0.03, 0.035), 0.15), avfasning=0)
        F.lada("butikram_mittemot", (2.3, 0.2, 0.25), (x, D + ute - 0.52, 2.65), F.mat_lack((0.05, 0.12, 0.08) if i % 2 else (0.25, 0.05, 0.04), 0.4), avfasning=0.01)
        for j in range(2):
            F.lada("fonster_mittemot", (1.0, 0.1, 1.5), (x, D + ute - 0.48, 4.2 + j * 2.6),
                   F.mat_ljus((1, 0.75, 0.45), 1.2) if (i + j) % 3 == 0 else F.mat_enkel((0.02, 0.025, 0.03), 0.1), avfasning=0)
            F.lada("bleck_mittemot", (1.2, 0.25, 0.06), (x, D + ute - 0.55, 3.42 + j * 2.6), F.mat_sno(), avfasning=0.02)
    # gatlykta i gränden
    F.lyktstolpe("lykta_ute", (2.8, D + 1.6, 0), 3.4, 120)
    # taxin som väntar
    tx = taxi(F, "taxi", (-0.4, D + 2.7, 0), rot_z=math.pi, lyktor=True)
    F.yta(tx, "taxi")
    F.dimma((30, 12, 12), (0, D + 6.2, 5), 0.045, (0.72, 0.76, 0.84), brus=0.3)
    # blågrått dagsljus utifrån
    F.ljus_yta("himmel", (fx, D + 3.5, 5.5), (fx, D, 0.5), (8, 4), 300, (0.6, 0.7, 0.95))
    fl = F.ljus_yta("fonsterljus", (fx, D - 0.6, fz), (fx, 1.5, 0.8), (fb, fh), 120, (0.6, 0.7, 0.95))
    fl.visible_camera = False
    F.ljus_sol("dagsljus", (0.2, -1, -0.6), 0.5, (0.7, 0.78, 1.0), 10)
    F.varld((0.3, 0.35, 0.45), 0.25)

    # --- hyllor från golv till tak ---
    hyllor = []
    # högra väggen
    for i, y in enumerate((1.4, 2.65, 3.9, 5.15)):
        hyllor.append(snabb_bokhylla(F, f"hylla_h{i}", (B / 2 - 0.18, y, 0), 1.22, H - 0.12, 0.32, 8, rot_z=-math.pi / 2, tra=hylltra, fyllnad=0.9, seed=i))
    # bakväggen vänster om fönstret
    hyllor.append(snabb_bokhylla(F, "hylla_b0", (-2.15, D - 0.18, 0), 1.2, H - 0.12, 0.32, 8, rot_z=0.0, tra=hylltra, fyllnad=0.9, seed=9))
    # vänstra väggen bakom disken
    for i, y in enumerate((1.0, 2.25)):
        hyllor.append(snabb_bokhylla(F, f"hylla_v{i}", (-B / 2 + 0.18, y, 0), 1.22, H - 0.12, 0.32, 8, rot_z=math.pi / 2, tra=hylltra, fyllnad=0.88, seed=20 + i))
    hg = F.grupp("hyllorna_g")
    F.koppla(hyllor, hg)
    F.yta(hg, "hyllorna")
    # stege mot högra hyllan
    st = F.grupp("stege")
    sd = []
    for s in (-1, 1):
        sd.append(F.lada("stege_ben", (0.04, 0.03, 2.6), (s * 0.2, 0, 1.3), hylltra))
    for i in range(8):
        sd.append(F.cylinder("stege_steg", 0.015, 0.4, (0, 0, 0.3 + i * 0.3), hylltra, rot=(0, math.pi / 2, 0)))
    F.koppla(sd, st)
    st.location = (B / 2 - 0.55, 3.3, 0)
    st.rotation_euler = (0.22, 0, math.pi / 2)

    # --- gardinen till bakrummet (vänstra väggen, längre in) ---
    gy = 4.4
    F.hal(r["vagg_v"], (-B / 2, gy, 1.1), (0.5, 1.1, 2.2))
    F.lada("bakrum", (0.1, 1.6, 2.6), (-B / 2 - 0.9, gy, 1.2), F.mat_puts((0.2, 0.17, 0.13)))
    F.ljus_punkt("bakrumsljus", (-B / 2 - 0.5, gy, 2.0), 15, (1, 0.7, 0.4), 0.1)
    sammet = F.mat_tyg((0.11, 0.006, 0.014), 0.0, 150)
    gard = F.grupp("gardin_g")
    gd = []
    for s, w in ((-1, 0.62), (1, 0.62)):
        o = F.lada("gardin", (0.08, w, 2.35), (-B / 2 + 0.1, gy + s * 0.3, 1.18), sammet, avfasning=0.03)
        m = o.modifiers.new("veck", "WAVE"); m.use_x = False; m.use_y = True
        m.height = 0.035; m.width = 0.1; m.narrowness = 1.0
        sub = o.modifiers.new("jämn", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
        gd.append(o)
    gd.append(F.cylinder("gardinstang", 0.015, 1.5, (-B / 2 + 0.12, gy, 2.38), F.mat_metall((0.7, 0.52, 0.28), 0.3), rot=(math.pi / 2, 0, 0)))
    F.koppla(gd, gard)
    F.yta(gard, "gardinen")
    F.lada("karm_bakrum", (0.12, 1.34, 0.12), (-B / 2 + 0.04, gy, 2.47), mork)

    # --- disken: lång, mörkt trä, längs vänstra sidan ---
    dxp, dy0, dy1 = -1.45, 1.0, 3.8
    dl = dy1 - dy0
    dk = F.grupp("disk_g")
    dd = [F.lada("disk_kropp", (0.62, dl, 0.92), (0, 0, 0.46), mork, avfasning=0.01),
          F.lada("disk_skiva", (0.72, dl + 0.08, 0.05), (0, 0, 0.945), F.mat_tra((0.12, 0.06, 0.028), 2, 0.22), avfasning=0.012),
          F.lada("disk_sockel", (0.66, dl, 0.1), (0.02, 0, 0.05), F.mat_tra((0.06, 0.03, 0.015), 2, 0.5))]
    for i in range(5):
        dd.append(F.lada("disk_spegel", (0.03, dl / 5 - 0.12, 0.6), (0.315, -dl / 2 + (i + 0.5) * dl / 5, 0.48), mork, avfasning=0.012))
    F.koppla(dd, dk)
    dk.location = (dxp, (dy0 + dy1) / 2, 0)
    F.yta(dk, "disk")
    tz = 0.97
    # kassaapparat i mässing
    mass = F.mat_metall((0.6, 0.4, 0.14), 0.2)
    ka = F.grupp("kassa")
    kd = [F.lada("kassa_kropp", (0.38, 0.4, 0.22), (0, 0, 0.11), mass, avfasning=0.02),
          F.lada("kassa_topp", (0.34, 0.26, 0.2), (0, -0.05, 0.3), mass, rot=(0.35, 0, 0), avfasning=0.02),
          F.lada("kassa_skylt", (0.24, 0.02, 0.07), (0, 0.06, 0.44), mass, avfasning=0.008),
          F.lada("kassa_lada", (0.38, 0.06, 0.08), (0, 0.0, 0.04), mork, avfasning=0.01)]
    tang = F.mat_lack((0.85, 0.82, 0.72), 0.3)
    for rr in range(3):
        for c in range(4):
            kd.append(F.cylinder("kassa_tangent", 0.016, 0.03, (-0.12 + c * 0.08, 0.15 + rr * 0.0, 0.24 - rr * 0.0), tang, sidor=12))
    kd.append(F.lada("kassa_vev", (0.03, 0.12, 0.03), (0.21, 0, 0.14), mass, avfasning=0.005))
    F.koppla(kd, ka)
    ka.location = (dxp + 0.05, 3.25, tz)
    ka.rotation_euler = (0, 0, math.pi / 2 + 0.15)
    F.koppla([ka], dk)
    # grön bankirlampa
    lampa = F.lampa_bord("gronlampa", (dxp + 0.08, 1.95, tz), farg_skarm=(0.02, 0.22, 0.08), energi=25, rot_z=math.pi / 2 + 0.3)
    F.koppla([lampa], dk)
    # böcker, papper och lupp på disken
    _bokstapel(F, "diskstapel", (dxp + 0.1, 1.25, tz), 6, 0.3, 11)
    F.koppla([bpy.data.objects["diskstapel"]], dk)
    oppen = F.grupp("oppen_bok")
    pap = F.mat_papper((0.8, 0.75, 0.6))
    F.koppla([F.lada("ob_v", (0.17, 0.24, 0.02), (-0.088, 0, 0.012), pap, rot=(0, 0.08, 0), avfasning=0.003),
              F.lada("ob_h", (0.17, 0.24, 0.02), (0.088, 0, 0.012), pap, rot=(0, -0.08, 0), avfasning=0.003),
              F.lada("ob_parm", (0.37, 0.26, 0.01), (0, 0, 0.004), F.mat_lader((0.25, 0.08, 0.04)), avfasning=0.003)], oppen)
    oppen.location = (dxp + 0.05, 2.6, tz)
    oppen.rotation_euler = (0, 0, math.pi / 2 - 0.1)
    F.koppla([oppen], dk)

    # Kessler bakom disken
    kes = F.figur("kessler", (-2.08, 2.65, 0), rot_z=math.pi / 2 + 0.55, hojd=1.68, rock=(0.25, 0.17, 0.1), hatt=False,
                  har=(0.62, 0.61, 0.58), hud=(0.55, 0.4, 0.33), glasogon=True, armar="fram", krage=False,
                  byxor=(0.12, 0.11, 0.1), axelbredd=0.95, scarf=None)
    hg_ = bpy.data.objects["kessler_huvudgrupp"]
    hg_.rotation_euler = (0.4, 0, -0.1)
    F.yta(kes, "kessler")

    # --- glasmontern (mitten-höger, förgrunden) ---
    mo = F.grupp("monter_g")
    karta = F.mat_bild(_karta_textur(), 0.7)
    md = [F.lada("monter_skap", (1.3, 0.62, 0.78), (0, 0, 0.39), mork, avfasning=0.01),
          F.lada("monter_botten", (1.22, 0.54, 0.02), (0, 0, 0.79), F.mat_tyg((0.1, 0.16, 0.1), 0.3, 120), avfasning=0)]
    glm = F.mat_glas((0.92, 0.96, 0.95), 0.02)
    for (st_, pl_) in [((1.26, 0.58, 0.006), (0, 0, 1.06)), ((1.26, 0.006, 0.26), (0, -0.29, 0.93)), ((1.26, 0.006, 0.26), (0, 0.29, 0.93)),
                       ((0.006, 0.58, 0.26), (-0.63, 0, 0.93)), ((0.006, 0.58, 0.26), (0.63, 0, 0.93))]:
        md.append(F.lada("monter_glas", st_, pl_, glm, avfasning=0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            md.append(F.lada("monter_kant", (0.025, 0.025, 0.28), (sx * 0.635, sy * 0.295, 0.93), mass, avfasning=0.003))
        md.append(F.lada("monter_list", (1.3, 0.025, 0.025), (0, sx * 0.295, 1.07), mass, avfasning=0.003))
        md.append(F.lada("monter_list2", (0.025, 0.6, 0.025), (sx * 0.635, 0, 1.07), mass, avfasning=0.003))
    k1 = F.plan("monter_karta1", (0.42, 0.3), (-0.3, 0.02, 0.805), karta, rot=(0, 0, 0.12))
    k2 = F.plan("monter_karta2", (0.36, 0.27), (0.22, -0.05, 0.808), karta, rot=(0, 0, -0.2))
    md += [k1, k2]
    rr = random.Random(5)
    silver = F.mat_metall((0.75, 0.74, 0.72), 0.3)
    brons = F.mat_metall((0.55, 0.32, 0.15), 0.35, 0.2)
    for i in range(9):
        md.append(F.cylinder("mynt", 0.018, 0.004, (0.38 + rr.uniform(-0.1, 0.14), rr.uniform(-0.2, 0.2), 0.805),
                             rr.choice([mass, silver, brons]), sidor=20))
    F.koppla(md, mo)
    mo.location = (1.05, 2.2, 0)
    mo.rotation_euler = (0, 0, 0.55)
    F.yta(mo, "montern")

    # --- bokstaplar på golvet ---
    for i, (x, y, n, s) in enumerate([(1.85, 1.2, 9, 1), (1.6, 0.9, 5, 2), (-0.55, 4.6, 11, 3), (-0.85, 4.75, 7, 4),
                                      (1.0, 4.9, 8, 5), (-0.6, 1.0, 4, 6), (2.0, 3.0, 10, 7), (-0.75, 3.3, 6, 8)]):
        _bokstapel(F, f"golvstapel{i}", (x, y, 0), n, rr.uniform(0, 3), s)
    # en trälåda med böcker
    F.lada("bokladan", (0.55, 0.38, 0.3), (1.2, 4.2, 0.15), F.mat_tra((0.3, 0.2, 0.1), 2, 0.7), rot=(0, 0, 0.4), avfasning=0.008)
    # matta vid disken
    F.lada("matta", (1.2, 2.4, 0.01), (0.1, 3.3, 0.005), F.mat_tyg((0.22, 0.07, 0.05), 0.3, 60), avfasning=0.003)

    # --- lampor ---
    for i, y in enumerate((1.8, 4.2)):
        F.taklampa(f"taklampa{i}", (0.2, y, H), energi=45, farg=(1, 0.72, 0.42))
    F.ljus_punkt("varmfyll", (0.5, 2.0, 2.4), 25, (1, 0.72, 0.45), 0.5)
    F.dimma((B, D - 0.6, H), (0, (D - 0.6) / 2, H / 2), 0.012, (0.9, 0.85, 0.78), anisotropi=0.5)

    F.kamera((1.35, -0.25, 1.62), (-0.45, 5.0, 1.25), 21)
    F.exponering(0.6)
    return {}


# ---------------------------------------------------------------------------
#  Brompton Cemetery
# ---------------------------------------------------------------------------
def _gravsten(F, namn, plats, rot, lut, mat, sno, r, typ=None):
    g = F.grupp(namn)
    typ = typ or r.choice(["rund", "rund", "spets", "kors", "kelt", "kelt"])
    d = []
    b = r.uniform(0.45, 0.75); h = r.uniform(0.7, 1.15); t = r.uniform(0.09, 0.14)
    if typ in ("rund", "spets"):
        d.append(F.lada(namn + "_platta", (b, t, h), (0, 0, h / 2), mat, avfasning=0.01))
        if typ == "rund":
            tp = F.cylinder(namn + "_topp", b / 2, t * 0.97, (0, 0, h), mat, rot=(math.pi / 2, 0, 0), sidor=32)
            for pol in tp.data.polygons:
                if len(pol.vertices) > 4:
                    pol.use_smooth = False
            d.append(tp)
            d.append(F.lada(namn + "_sno", (b * 0.45, t + 0.015, 0.035), (0, 0, h + b / 2 - 0.005), sno, avfasning=0.012))
        else:
            tp = F.cylinder(namn + "_topp", b * 0.72, 0.4, (0, 0, h + 0.1), mat, sidor=4, radie2=0.0)
            tp.rotation_euler = (0, 0, math.pi / 4); tp.scale = (1, t / b * 1.2, 0.6)
            d.append(tp)
            d.append(F.lada(namn + "_sno", (b * 0.6, t + 0.02, 0.04), (0, 0, h + 0.05), sno, avfasning=0.015))
    else:
        h = h * 1.2
        d.append(F.lada(namn + "_fot", (0.6, 0.35, 0.25), (0, 0, 0.12), mat, avfasning=0.015))
        d.append(F.lada(namn + "_fot_sno", (0.62, 0.37, 0.04), (0, 0, 0.26), sno, avfasning=0.015))
        d.append(F.lada(namn + "_stam", (0.13, 0.11, h), (0, 0, 0.25 + h / 2), mat, avfasning=0.008))
        d.append(F.lada(namn + "_arm", (0.5, 0.11, 0.13), (0, 0, 0.25 + h * 0.75), mat, avfasning=0.008))
        d.append(F.lada(namn + "_arm_sno", (0.5, 0.12, 0.03), (0, 0, 0.25 + h * 0.75 + 0.075), sno, avfasning=0.01))
        d.append(F.lada(namn + "_stam_sno", (0.14, 0.12, 0.03), (0, 0, 0.25 + h + 0.015), sno, avfasning=0.01))
        if typ == "kelt":
            bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.025, location=(0, 0, 0.25 + h * 0.75),
                                             rotation=(math.pi / 2, 0, 0), major_segments=32, minor_segments=8)
            ring = bpy.context.object; ring.name = namn + "_ring"; ring.data.materials.append(mat)
            ring.scale = (1, 1, 2.0)
            d.append(ring)
    F.koppla(d, g)
    g.location = plats
    g.rotation_euler = (lut[0], lut[1], rot)
    return g


def _kraka(F, namn, plats, rot, mat):
    g = F.grupp(namn)
    d = [F.klot(namn + "_kropp", 0.1, (0, 0, 0.1), mat, skala=(0.55, 1.0, 0.65)),
         F.klot(namn + "_huvud", 0.055, (0, -0.1, 0.18), mat),
         F.cylinder(namn + "_nabb", 0.02, 0.07, (0, -0.17, 0.17), mat, rot=(math.pi / 2 + 0.2, 0, 0), radie2=0.0, sidor=8),
         F.lada(namn + "_stjart", (0.06, 0.16, 0.02), (0, 0.15, 0.06), mat, rot=(0.5, 0, 0), avfasning=0.008)]
    F.koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot)
    return g


def kyrkogard(F):
    """Brompton Cemetery i skymning och dimma, januari 1963."""
    _bokmat.clear()
    rr = random.Random(1963)
    sno = F.mat_sno()
    mark = F.lada("mark", (80, 80, 0.2), (0, 20, -0.1), F.mat_sno((0.62, 0.65, 0.7)), avfasning=0)
    # gräsfläckar och smuts på snön
    gang = F.lada("grusgang", (2.4, 60, 0.04), (0.2, 22, 0.0), F.mat_gata((0.17, 0.155, 0.14), 0.3, kullersten=False, sno=0.55), avfasning=0)
    for s in (-1, 1):
        F.lada("gangkant", (0.12, 60, 0.08), (0.2 + s * 1.26, 22, 0.02), F.mat_sten((0.35, 0.34, 0.32), 3), avfasning=0.01)
    sten = F.mat_sten((0.42, 0.41, 0.38), 2.5, 0.85, 0.45)
    sot = F.mat_sten((0.24, 0.23, 0.22), 1.5, 0.9, 0.55)
    mork_sten = F.mat_sten((0.32, 0.31, 0.29), 2, 0.85, 0.5)

    # --- monumentet med ängeln (mellangrunden, vänster) ---
    mx, my = -2.7, 9.2
    mon = F.grupp("monument_g")
    md = []
    md.append(F.lada("mon_trappa", (2.9, 2.9, 0.22), (0, 0, 0.11), sot, avfasning=0.02))
    md.append(F.lada("mon_trappa_sno", (2.95, 2.95, 0.04), (0, 0, 0.23), sno, avfasning=0.02))
    md.append(F.lada("mon_sockel", (2.3, 2.3, 1.15), (0, 0, 0.22 + 0.575), sot, avfasning=0.02))
    md.append(F.lada("mon_sockellist", (2.45, 2.45, 0.14), (0, 0, 1.37 + 0.07), sot, avfasning=0.03))
    md.append(F.lada("mon_sockellist_sno", (2.5, 2.5, 0.05), (0, 0, 1.53), sno, avfasning=0.03))
    md.append(F.lada("mon_kropp", (1.6, 1.6, 1.4), (0, 0, 1.51 + 0.7), sot, avfasning=0.02))
    # inskriptionstavla
    md.append(F.lada("mon_tavla", (0.9, 0.04, 0.7), (0, -0.82, 2.25), mork_sten, avfasning=0.01))
    for i, txt in enumerate(["IN MEMORIAM", "EDWARD ASHCOMBE", "1821 – 1889", "HE IS NOT HERE"]):
        md.append(F.text("mon_text", txt, (0, -0.845, 2.48 - i * 0.14), 0.07 if i else 0.06, F.mat_enkel((0.12, 0.12, 0.11), 0.9),
                         djup=0.002, typsnitt=_typsnitt(SERIF_R)))
    md.append(F.lada("mon_topplist", (1.85, 1.85, 0.16), (0, 0, 2.91 + 0.08), sot, avfasning=0.03))
    md.append(F.lada("mon_topplist_sno", (1.9, 1.9, 0.06), (0, 0, 3.1), sno, avfasning=0.03))
    md.append(F.lada("mon_piedestal", (0.9, 0.9, 0.5), (0, 0, 3.07 + 0.25), sot, avfasning=0.02))
    md.append(F.lada("mon_piedestal_sno", (0.94, 0.94, 0.05), (0, 0, 3.6), sno, avfasning=0.02))
    # pilastrar i hörnen
    for sx in (-1, 1):
        for sy in (-1, 1):
            md.append(F.lada("mon_pilaster", (0.2, 0.2, 1.4), (sx * 0.8, sy * 0.8, 2.21), sot, avfasning=0.02))
    for i in range(1, 4):
        md.append(F.lada("mon_fog", (2.31, 2.31, 0.012), (0, 0, 0.22 + i * 0.29), F.mat_enkel((0.08, 0.08, 0.08), 0.9), avfasning=0))
    F.koppla(md, mon)
    mon.location = (mx, my, 0)
    mon.rotation_euler = (0, 0, 0.35)
    # ängeln
    ang = F.figur("angeln", (0, 0, 0), rot_z=0.0, hojd=1.75, hatt=False, kjol=True, armar="fram", krage=False, harlangd=0.7,
                  rocklangd=1.9, axelbredd=0.9)
    bpy.data.objects["angeln_huvudgrupp"].rotation_euler = (0.45, 0, 0)
    vd = []
    for s in (-1, 1):
        v = F.klot("angeln_vinge", 0.5, (s * 0.32, 0.22, 1.25), None, skala=(0.09, 0.42, 1.25))
        v.rotation_euler = (0.35, s * 0.35, s * 0.45)
        vd.append(v)
        v2 = F.klot("angeln_vingspets", 0.35, (s * 0.45, 0.4, 1.7), None, skala=(0.08, 0.45, 0.9))
        v2.rotation_euler = (-0.25, s * 0.5, s * 0.6)
        vd.append(v2)
    vd.append(F.cylinder("angeln_dräkt", 0.32, 1.05, (0, 0.0, 0.53), None, radie2=0.17, sidor=32))
    F.koppla(vd, ang)
    stenmat = F.mat_sten((0.38, 0.37, 0.35), 2.0, 0.85, 0.5)
    _sten_figur(F, ang, stenmat)
    F.koppla([ang], mon)
    ang.location = (0, 0, 3.625)
    ang.scale = (1.2, 1.2, 1.2)
    ang.rotation_euler = (0, 0, 0)
    asno = F.klot("angeln_sno_axlar", 0.25, (0, 0, 1.47), sno, skala=(1.2, 0.6, 0.12))
    F.koppla([asno], ang)
    asno.location = (0, 0, 1.47)
    F.yta(mon, "angel")

    # den lösa stenen i sockeln (framsidan mot kameran, nere till höger)
    bpy.context.view_layer.update()
    ls = F.grupp("losa_g")
    lsd = [F.lada("losa_stenen", (0.56, 0.16, 0.34), (0, -0.06, 0), sten, rot=(0.0, 0.07, 0.12), avfasning=0.015),
           F.lada("losa_skugga", (0.6, 0.02, 0.38), (0, 0.04, 0), F.mat_enkel((0.01, 0.01, 0.01), 0.9), avfasning=0)]
    zon = F.lada("losa_klickzon", (1.15, 0.05, 0.75), (0, -0.2, 0.0), _alfa_mat(), avfasning=0)
    _osynlig(zon)
    lsd.append(zon)
    F.koppla(lsd, ls)
    F.koppla([ls], mon)
    ls.location = (0.45, -1.15 - 0.02, 0.55)
    ls.rotation_euler = (0, 0, 0)
    F.yta(ls, "losa_stenen")

    # --- gravstenar ---
    platser = []
    for i in range(70):
        for _ in range(30):
            x = rr.uniform(-12, 12); y = rr.uniform(1.5, 26)
            if abs(x - 0.2) < 2.0:
                continue
            if abs(x - mx) < 2.4 and abs(y - my) < 2.4:
                continue
            if any((x - a) ** 2 + (y - b) ** 2 < 1.4 for a, b in platser):
                continue
            platser.append((x, y)); break
    kam = Vector((0.6, -1.8)); tx_ = Vector((0.5, 20.0)) - kam
    def skymmer(x, y):
        v = Vector((x, y)) - kam
        return v.length < tx_.length and abs(math.atan2(v.x, v.y) - math.atan2(tx_.x, tx_.y)) < math.atan(1.6 / v.length) + 0.09
    platser = [p for p in platser if not skymmer(*p)]
    for i, (x, y) in enumerate(platser):
        lut = (rr.uniform(-0.18, 0.12), rr.uniform(-0.12, 0.12))
        m = rr.choice([sten, mork_sten, sot])
        _gravsten(F, f"grav{i}", (x, y, 0), rr.uniform(-0.25, 0.25), lut, m, sno, rr)
    # några stenar närmare i förgrunden till höger
    _gravsten(F, "grav_fram1", (2.6, 2.6, 0), -0.3, (-0.15, 0.08), mork_sten, sno, rr, "kelt")
    _gravsten(F, "grav_fram2", (4.6, 2.6, 0), 0.2, (0.1, -0.12), sten, sno, rr, "rund")
    _gravsten(F, "grav_fram3", (-1.6, 2.2, 0), 0.15, (-0.2, 0.05), sten, sno, rr, "rund")

    # --- kala träd ---
    bark = F.mat_tra((0.045, 0.04, 0.035), 3, 0.95)
    for i, (x, y, h) in enumerate([(-6.5, 10, 10), (5.5, 7.5, 9), (-4.0, 18, 11), (7.0, 17, 10), (3.2, 24, 8), (-9, 4, 9)]):
        snabbt_trad(F, f"trad{i}", (x, y, 0), h, mat=bark, seed=i + 3)
    # gren med kråkor (till höger, ovanför lyktan)
    grenmat = bark
    g1 = F.cylinder("krakgren", 0.05, 4.2, (3.3, 7.4, 4.25), grenmat, rot=(0, math.pi / 2 - 0.12, 0.3), radie2=0.025, sidor=10)
    krakmat = F.mat_enkel((0.01, 0.01, 0.012), 0.7)
    for i, (x, rot) in enumerate([(2.0, 0.6), (2.6, -0.4), (3.5, 1.4)]):
        z = 4.25 + (x - 3.3) * math.tan(0.12) * -1 + 0.05
        _kraka(F, f"kraka{i}", (x, 7.4 + (x - 3.3) * 0.31 * 0, z), rot, krakmat)

    # --- gaslyktan ---
    F.lyktstolpe("gaslykta", (1.9, 10.5, 0), 3.2, 260, (1.0, 0.62, 0.28))
    F.lada("gaslykta_sno", (0.4, 0.4, 0.04), (1.9, 10.5, 3.79), sno, avfasning=0.02)

    # --- smidesjärnsgrinden och muren mot gatan ---
    gy = 17.0
    jarn = F.mat_lack((0.02, 0.022, 0.02), 0.45)
    gr = F.grupp("grind_g")
    gd = []
    for s in (-1, 1):
        gd.append(F.lada("grind_pelare", (0.6, 0.6, 3.0), (s * 1.9, 0, 1.5), sten, avfasning=0.02))
        gd.append(F.lada("grind_pelartopp", (0.75, 0.75, 0.15), (s * 1.9, 0, 3.07), sten, avfasning=0.02))
        gd.append(F.klot("grind_kula", 0.2, (s * 1.9, 0, 3.35), sten))
        gd.append(F.lada("grind_pelare_sno", (0.77, 0.77, 0.05), (s * 1.9, 0, 3.17), sno, avfasning=0.02))
    # två grindblad som står öppna inåt (mot kameran)
    for s_ in (-1, 1):
        n = Nat()
        for i in range(13):
            x = 0.06 + i * 0.12          # från gångjärnet och utåt
            xc = 1.6 - x                 # avstånd till mitten
            hh = 2.3 + 0.35 * math.cos((xc / 1.6) * math.pi / 2)
            n.cyl(0.013, 0.013, hh, (x, 0, hh / 2), jarn, sidor=8)
            n.cyl(0.028, 0.0, 0.1, (x, 0, hh + 0.05), jarn, sidor=8)
        for z in (0.25, 1.1, 2.05):
            n.lada((1.55, 0.04, 0.05), (0.78, 0, z), jarn)
        n.lada((0.05, 0.05, 2.6), (1.55, 0, 1.3), jarn)
        n.lada((0.05, 0.05, 2.6), (0.02, 0, 1.3), jarn)
        for k in range(4):
            n.cyl(0.12, 0.12, 0.02, (0.4 + k * 0.38, 0, 1.58), jarn, rot=(math.pi / 2, 0, 0), sidor=12)
        bl = n.bygg("grind_blad")
        bl.location = (s_ * 1.58, 0, 0)
        bl.rotation_euler = (0, 0, math.pi if s_ > 0 else 0)
        bl.rotation_euler.z += s_ * 1.15
        gd.append(bl)
    F.koppla(gd, gr)
    gr.location = (0.2, gy, 0)
    F.yta(gr, "grind")
    # mur och staket åt sidorna
    for s in (-1, 1):
        F.lada("mur", (14, 0.4, 0.8), (0.2 + s * 9.2, gy, 0.4), sot, avfasning=0.02)
        F.lada("mur_sno", (14, 0.45, 0.06), (0.2 + s * 9.2, gy, 0.83), sno, avfasning=0.02)
        for i in range(70):
            x = 0.2 + s * (2.3 + i * 0.2)
            F.cylinder("staket", 0.012, 1.4, (x, gy, 1.5), jarn, sidor=6)
        F.lada("staket_tvar", (14, 0.03, 0.04), (0.2 + s * 9.2, gy, 2.0), jarn, avfasning=0)

    # --- gatan bakom grinden med taxin ---
    F.lada("gatan", (80, 8, 0.1), (0, gy + 4.5, 0.0), F.mat_gata((0.06, 0.06, 0.065), 0.8, sno=0.3), avfasning=0)
    husmat = F.mat_tegel((0.3, 0.2, 0.14), (0.4, 0.38, 0.36), 1.0, 0.6)
    tegelsten = F.mat_enkel((0.08, 0.075, 0.07), 0.9)
    fonljus = F.mat_ljus((1, 0.72, 0.42), 2.5)
    x = -30.0
    hr = random.Random(7)
    while x < 30:
        bb = hr.uniform(6, 10); hh = hr.uniform(8, 12)
        F.lada("hus_bortom", (bb, 6, hh), (x + bb / 2, gy + 14, hh / 2), husmat, avfasning=0)
        F.lada("hus_tak", (bb, 4.5, 1.6), (x + bb / 2, gy + 14, hh + 0.5), tegelsten, rot=(0.0, 0, 0), avfasning=0.6)
        for c in range(hr.randint(1, 3)):
            F.lada("skorsten", (0.7, 0.5, 1.6), (x + hr.uniform(1, bb - 1), gy + 13.5, hh + 1.3), husmat, avfasning=0.02)
        for i in range(int(bb // 2.2)):
            for j in range(int((hh - 1) // 3)):
                if hr.random() < 0.3:
                    F.lada("husfonster", (0.9, 0.1, 1.4), (x + 1.2 + i * 2.2, gy + 10.95, 1.8 + j * 3.0), fonljus, avfasning=0)
        x += bb + 0.05
    tx = taxi(F, "taxi", (0.5, gy + 3.0, 0), rot_z=-math.pi / 2 + 0.3, lyktor=True)
    F.yta(tx, "taxi")
    F.lyktstolpe("gatlykta", (-3.2, gy + 1.4, 0), 4.2, 260, (1.0, 0.7, 0.36))

    # --- himmel, ljus och dimma ---
    F.varld((0.12, 0.14, 0.21), 0.55)
    F.ljus_sol("skymning", (-0.4, 1.0, -0.25), 0.35, (0.75, 0.6, 0.6), 6)
    F.ljus_yta("himmelsfyll", (0, 3, 12), (0, 8, 0), (30, 30), 250, (0.55, 0.65, 0.9))
    F.dimma((70, 70, 20), (0, 25, 9.5), 0.04, (0.68, 0.72, 0.82), anisotropi=0.4, brus=0.35)

    F.kamera((0.7, -2.6, 1.6), (-0.8, 12, 3.3), 24)
    F.exponering(0.8)
    return {}


SCENER = {"bokhandel": bokhandel, "kyrkogard": kyrkogard}
