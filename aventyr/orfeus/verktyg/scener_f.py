"""Scener: Berlin – Checkpoint Charlie (natt, snöfall) och Friedrichstraße i Östberlin (skymning)."""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

TEX = Path(__file__).resolve().parent / "texturer"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_C = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"


_KUB_V = [(-0.5, -0.5, -0.5), (0.5, -0.5, -0.5), (0.5, 0.5, -0.5), (-0.5, 0.5, -0.5),
          (-0.5, -0.5, 0.5), (0.5, -0.5, 0.5), (0.5, 0.5, 0.5), (-0.5, 0.5, 0.5)]
_KUB_F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def _snabb_lada(F):
    """Samma som F.lada men utan bpy.ops (som blir mycket långsamt när scenen har tusentals objekt)."""
    def lada(namn, storlek, plats, mat=None, rot=(0, 0, 0), avfasning=0.005, forälder=None):
        me = bpy.data.meshes.new(namn)
        me.from_pydata([(x * storlek[0], y * storlek[1], z * storlek[2]) for x, y, z in _KUB_V], [], _KUB_F)
        me.uv_layers.new(name="UVMap")
        me.update()
        o = bpy.data.objects.new(namn, me)
        bpy.context.scene.collection.objects.link(o)
        o.location = plats
        o.rotation_euler = rot
        F._avfasa(o, avfasning)
        if mat:
            me.materials.append(mat)
        if forälder:
            o.parent = forälder
            bpy.context.view_layer.update()
            o.matrix_parent_inverse = forälder.matrix_world.inverted()
        return o
    return lada


def _med_snabb(fn):
    def inner(F):
        gammal = F.lada
        F.lada = _snabb_lada(F)
        try:
            return fn(F)
        finally:
            F.lada = gammal
    inner.__name__ = fn.__name__
    inner.__doc__ = fn.__doc__
    return inner


# ---------------------------------------------------------------------------
#  Hjälpfunktioner
# ---------------------------------------------------------------------------
def _font(fil, storlek):
    from PIL import ImageFont
    try:
        return ImageFont.truetype(fil, storlek)
    except OSError:
        return ImageFont.truetype(FONT_B, storlek)


def _smutsa(im, styrka=0.18, seed=1):
    """Smuts, fläckar och rostrinnor på en skyltbild (PIL RGB)."""
    import numpy as np
    from PIL import Image, ImageFilter
    r = np.random.default_rng(seed)
    a = np.asarray(im).astype(np.float32) / 255
    h, w = a.shape[:2]
    brus = r.random((max(2, h // 16), max(2, w // 16))).astype(np.float32)
    b = np.asarray(Image.fromarray((brus * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
                   .filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    rinn = np.zeros((h, w), np.float32)
    for _ in range(int(w / 40)):
        x = r.integers(0, w); y0 = r.integers(0, h // 3); L = r.integers(h // 6, h)
        rinn[y0:y0 + L, max(0, x - 1):x + 2] += r.uniform(0.2, 0.6)
    rinn = np.asarray(Image.fromarray((np.clip(rinn, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
    f = 1 - styrka * b - styrka * 0.8 * rinn
    a = a * f[..., None]
    a[..., 0] += rinn * styrka * 0.08
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def _textur_skylt():
    """Den stora skylten vid Checkpoint Charlie."""
    from PIL import Image, ImageDraw
    W, H = 1600, 1000
    im = Image.new("RGB", (W, H), (236, 234, 226))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, W - 13, H - 13], outline=(20, 20, 20), width=14)
    rader = [("YOU ARE LEAVING", 128), ("THE AMERICAN SECTOR", 128),
             ("ВЫ ВЫЕЗЖАЕТЕ ИЗ", 92), ("АМЕРИКАНСКОГО СЕКТОРА", 92),
             ("VOUS SORTEZ", 92), ("DU SECTEUR AMÉRICAIN", 92),
             ("SIE VERLASSEN", 104), ("DEN AMERIKANISCHEN SEKTOR", 104)]
    y = 46
    for i, (s, st) in enumerate(rader):
        f = _font(FONT_C, st)
        tw = d.textlength(s, font=f)
        if tw > W - 90:
            f = _font(FONT_C, int(st * (W - 90) / tw)); tw = d.textlength(s, font=f)
        d.text(((W - tw) / 2, y), s, fill=(16, 16, 16), font=f)
        y += f.size * 1.06 + (14 if i % 2 else 0)
    return _smutsa(im, 0.2, 3)


def _textur_flagga():
    """USA:s flagga (50 stjärnor)."""
    from PIL import Image, ImageDraw
    W, H = 1140, 600
    im = Image.new("RGB", (W, H), (240, 238, 232))
    d = ImageDraw.Draw(im)
    rod, bla = (150, 22, 34), (28, 32, 82)
    for i in range(13):
        if i % 2 == 0:
            d.rectangle([0, i * H / 13, W, (i + 1) * H / 13], fill=rod)
    cw, ch = W * 0.4, H * 7 / 13
    d.rectangle([0, 0, cw, ch], fill=bla)
    for r in range(9):
        n = 6 if r % 2 == 0 else 5
        for c in range(n):
            x = cw / 12 * (2 * c + 1 + (r % 2)); y = ch / 10 * (r + 1)
            pts = []
            for k in range(10):
                rr = 12 if k % 2 == 0 else 5
                a = -math.pi / 2 + k * math.pi / 5
                pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
            d.polygon(pts, fill=(240, 238, 232))
    return _smutsa(im, 0.15, 5)


def _textur_gatuskylt(namn="Friedrichstraße"):
    from PIL import Image, ImageDraw
    W, H = 900, 200
    im = Image.new("RGB", (W, H), (232, 230, 222))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 9, H - 9], outline=(15, 15, 15), width=8)
    f = _font(FONT_B, 96)
    tw = d.textlength(namn, font=f)
    if tw > W - 60:
        f = _font(FONT_B, int(96 * (W - 60) / tw)); tw = d.textlength(namn, font=f)
    d.text(((W - tw) / 2, (H - f.size) / 2 - 10), namn, fill=(12, 12, 12), font=f)
    return _smutsa(im, 0.22, 7)


def _textur_kurskylt():
    from PIL import Image, ImageDraw
    W, H = 1000, 180
    im = Image.new("RGB", (W, H), (236, 236, 230))
    d = ImageDraw.Draw(im)
    d.rectangle([6, 6, W - 7, H - 7], outline=(20, 20, 20), width=6)
    f = _font(FONT_B, 100)
    s = "U.S. ARMY CHECKPOINT"
    tw = d.textlength(s, font=f)
    if tw > W - 50:
        f = _font(FONT_B, int(100 * (W - 50) / tw)); tw = d.textlength(s, font=f)
    d.text(((W - tw) / 2, (H - f.size) / 2 - 8), s, fill=(15, 15, 15), font=f)
    return _smutsa(im, 0.2, 9)


def _textur_haltestelle():
    """Hållplatsskylt: gul rund skylt med grönt H och en skylt "Haltestelle"."""
    from PIL import Image, ImageDraw
    W, H = 600, 860
    im = Image.new("RGB", (W, H), (40, 44, 40))
    d = ImageDraw.Draw(im)
    gul, gron = (226, 188, 40), (24, 110, 60)
    d.ellipse([20, 10, W - 20, W - 30], fill=gul, outline=gron, width=26)
    f = _font(FONT_B, 380)
    tw = d.textlength("H", font=f)
    d.text(((W - tw) / 2, 40), "H", fill=gron, font=f)
    d.rectangle([20, W, W - 20, H - 20], fill=gul, outline=gron, width=12)
    f2 = _font(FONT_B, 82)
    s = "Haltestelle"
    tw = d.textlength(s, font=f2)
    if tw > W - 80:
        f2 = _font(FONT_B, int(82 * (W - 80) / tw)); tw = d.textlength(s, font=f2)
    d.text(((W - tw) / 2, W + 40), s, fill=gron, font=f2)
    f3 = _font(FONT_B, 60)
    s = "22  46"
    tw = d.textlength(s, font=f3)
    d.text(((W - tw) / 2, W + 150), s, fill=(25, 25, 25), font=f3)
    return _smutsa(im, 0.25, 11)


def _textur_ho():
    from PIL import Image, ImageDraw
    W, H = 1400, 200
    im = Image.new("RGB", (W, H), (150, 140, 118))
    d = ImageDraw.Draw(im)
    f = _font(FONT_B, 120)
    s = "HO  LEBENSMITTEL"
    tw = d.textlength(s, font=f)
    d.text(((W - tw) / 2, 20), s, fill=(60, 40, 30), font=f)
    return _smutsa(im, 0.45, 13)


def _textur_tram():
    """Linjeskylt på spårvagnen."""
    from PIL import Image, ImageDraw
    W, H = 600, 140
    im = Image.new("RGB", (W, H), (25, 22, 18))
    d = ImageDraw.Draw(im)
    f = _font(FONT_B, 92)
    s = "22  Pankow"
    tw = d.textlength(s, font=f)
    d.text(((W - tw) / 2, 12), s, fill=(255, 235, 190), font=f)
    return im


def _bildfil(namn, skapa):
    TEX.mkdir(parents=True, exist_ok=True)
    fil = TEX / namn
    skapa().save(fil)
    return fil


def _osynlig(F):
    """Material som inte syns i bilden (för klickytor som behöver vara större än föremålet)."""
    m = bpy.data.materials.new("osynlig")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    t = nt.nodes.new("ShaderNodeBsdfTransparent")
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(t.outputs[0], o.inputs["Surface"])
    return m


def _proxy(F, namn, storlek, plats, rot=(0, 0, 0)):
    o = F.lada(namn, storlek, plats, _osynlig(F), rot=rot, avfasning=0)
    if hasattr(o, "visible_shadow"):
        o.visible_shadow = False
    for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        if hasattr(o, attr):
            setattr(o, attr, False)
    return o


def _bildplan(F, namn, fil, storlek, plats, rot, grovhet=0.6, ljus=0.0):
    m = F.mat_bild(fil, grovhet)
    if ljus:
        p = m.node_tree.nodes.get("Principled BSDF")
        t = [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"][0]
        m.node_tree.links.new(t.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = ljus
    return F.plan(namn, storlek, plats, m, rot)


def _mesh(namn, verts, faces, mat):
    me = bpy.data.meshes.new(namn)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(namn, me)
    bpy.context.scene.collection.objects.link(o)
    if mat:
        me.materials.append(mat)
    return o


def snofall(F, kam, xr, yr, zr, antal=6000, storlek=0.014, seed=2, ljus=0.0):
    """Fallande snö: små avlånga flingor (rörelseoskärpa) som vänder sig mot kameran."""
    r = random.Random(seed)
    kam = Vector(kam)
    V, Fa = [], []
    upp = Vector((0, 0, 1))
    while len(Fa) < antal:
        p = Vector((r.uniform(*xr), r.uniform(*yr), r.uniform(*zr)))
        d = kam - p
        if d.length < 1.2:
            continue
        d.normalize()
        hog = d.cross(upp)
        if hog.length < 1e-4:
            continue
        hog.normalize()
        s = storlek * r.uniform(0.6, 1.4)
        drift = Vector((r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), 1)).normalized()
        w, h = s * 0.5, s * 2.2
        i = len(V)
        V += [p - hog * w - drift * h, p + hog * w - drift * h, p + hog * w + drift * h, p - hog * w + drift * h]
        Fa.append((i, i + 1, i + 2, i + 3))
    m, nt, pr = F._mat("snöflinga")
    pr.inputs["Base Color"].default_value = (0.92, 0.94, 0.97, 1)
    pr.inputs["Roughness"].default_value = 0.9
    F._in(pr, "Transmission Weight", "Transmission").default_value = 0.3
    if ljus:
        pr.inputs["Emission Color"].default_value = (0.8, 0.85, 0.95, 1)
        pr.inputs["Emission Strength"].default_value = ljus
    o = _mesh("snofall", V, Fa, m)
    if hasattr(o, "visible_shadow"):
        o.visible_shadow = False
    F.kartdold(o)
    return o


def _skivor(F, namn, centra, mat, normal, radier, djup=0.0):
    """Många små runda skivor i en mesh (kulhål, fläckar) på en fasad med normal ±X."""
    V, Fa = [], []
    sx = 1 if normal > 0 else -1
    for (c, rad) in zip(centra, radier):
        x, y, z = c
        i = len(V)
        V.append((x + sx * djup, y, z))
        n = 9
        for k in range(n):
            a = 2 * math.pi * k / n
            V.append((x + sx * djup, y + rad * math.cos(a), z + rad * math.sin(a)))
        for k in range(n):
            Fa.append((i, i + 1 + k, i + 1 + (k + 1) % n))
    return _mesh(namn, V, Fa, mat)


def fasad(F, namn, x, y0, y1, hojd, sida, mat, vaningar=4, fon_b=1.15, fon_h=1.6, delning=3.0, spikad=0.8,
          ljusa=(), skada=0.0, seed=1, takfot=True, sno=None, bottenvaning="fonster", skorstenar=2, djup=10.0,
          hal=None, utelamna=()):
    """Ett hus längs gatan. Fasaden ligger i x och vetter mot gatan (sida=-1: huset till vänster, fasaden mot +X;
    sida=+1: till höger, fasaden mot -X). Fönster i rader, igenspikade (andel spikad) eller mörka/upplysta.
    ljusa = [(våning, fönsterindex), ...] med upplysta fönster. hal = (ycentrum, bredd, höjd) för en portgång.
    utelamna = fönsterpositioner (våning, index) som inte byggs."""
    r = random.Random(seed)
    ut = sida * -1        # riktning ut mot gatan i x
    L = y1 - y0
    yc = (y0 + y1) / 2
    hus = F.lada(namn, (djup, L, hojd), (x + sida * djup / 2, yc, hojd / 2), mat, avfasning=0)
    if hal:
        hy, hb, hh = hal
        F.hal(hus, (x + sida * (djup * 0.4 - 0.2), hy, hh / 2 - 0.2), (djup * 0.8, hb, hh + 0.4))
    sno = sno or F.mat_sno()
    morkt = F.mat_enkel((0.012, 0.013, 0.015), 0.35)
    bradmat = F.mat_tra((0.17, 0.14, 0.11), 1.2, 0.85)
    ram = F.mat_lack((0.32, 0.31, 0.28), 0.6)
    sten = F.mat_sten((0.4, 0.39, 0.36), 2, 0.85, 0.35)
    vh = (hojd - 0.6) / vaningar
    n = max(1, int(L / delning))
    steg = L / n
    for j in range(vaningar):
        z = 0.6 + vh * j + vh * 0.5 + 0.1
        if j == 0 and bottenvaning == "inget":
            continue
        for i in range(n):
            y = y0 + steg * (i + 0.5)
            if (j, i) in utelamna:
                continue
            if hal and abs(y - hal[0]) < hal[1] / 2 + fon_b / 2 + 0.1 and z - fon_h / 2 < hal[2] + 0.2:
                continue
            bb, hh = (fon_b * 1.25, fon_h * 1.15) if j == 0 else (fon_b, fon_h)
            if j == 0:
                z0 = 0.35 + hh / 2 + 0.25
            else:
                z0 = z
            fx = x + ut * 0.012
            # fönstersmyg (mörk insänkning) och omfattning
            if (j, i) in ljusa:
                gl = F.lada(namn + "_ljusfonster", (0.03, bb, hh), (fx, y, z0),
                            F.mat_ljus((1.0, 0.72, 0.42), r.uniform(1.5, 3.0)), avfasning=0)
            else:
                F.lada(namn + "_fonster", (0.03, bb, hh), (fx, y, z0), morkt, avfasning=0)
            for s in (-1, 1):
                F.lada(namn + "_omfattning", (0.06, 0.09, hh + 0.1), (x + ut * 0.03, y + s * (bb / 2 + 0.04), z0), sten, avfasning=0.01)
            F.lada(namn + "_overstycke", (0.08, bb + 0.26, 0.14), (x + ut * 0.04, y, z0 + hh / 2 + 0.08), sten, avfasning=0.01)
            F.lada(namn + "_bleck", (0.2, bb + 0.2, 0.06), (x + ut * 0.1, y, z0 - hh / 2 - 0.03), sten, avfasning=0.01)
            F.lada(namn + "_snobleck", (0.18, bb + 0.12, 0.05), (x + ut * 0.11, y, z0 - hh / 2 + 0.02), sno, avfasning=0.02)
            if (j, i) not in ljusa and r.random() < spikad:
                # igenspikat med brädor
                antal = r.randint(4, 6)
                for b in range(antal):
                    zb = z0 - hh / 2 + hh * (b + 0.5) / antal
                    F.lada(namn + "_brada", (0.025, bb + 0.16, hh / antal * 0.86), (x + ut * 0.045, y, zb), bradmat,
                           rot=(r.uniform(-0.04, 0.04), 0, 0), avfasning=0.004)
                F.lada(namn + "_brada_diag", (0.025, 0.16, math.hypot(bb, hh) * 0.95), (x + ut * 0.07, y, z0), bradmat,
                       rot=(math.atan2(bb, hh) * (1 if r.random() < 0.5 else -1), 0, 0), avfasning=0.004)
            elif (j, i) not in ljusa:
                # mörkt fönster med spröjs
                for s in (-1, 0, 1):
                    F.lada(namn + "_sprojs", (0.03, 0.035, hh), (x + ut * 0.03, y + s * bb / 2 * 0.98, z0), ram, avfasning=0.003)
                F.lada(namn + "_sprojs", (0.03, bb, 0.035), (x + ut * 0.03, y, z0 + hh * 0.18), ram, avfasning=0.003)
    # sockel
    if hal:
        for (a_, b_) in ((y0, hal[0] - hal[1] / 2), (hal[0] + hal[1] / 2, y1)):
            F.lada(namn + "_sockel", (0.1, b_ - a_, 0.6), (x + ut * 0.04, (a_ + b_) / 2, 0.3), sten, avfasning=0.01)
        F.lada(namn + "_portvalv", (0.12, hal[1] + 0.3, 0.35), (x + ut * 0.05, hal[0], hal[2] + 0.17), sten, avfasning=0.015)
        for s_ in (-1, 1):
            F.lada(namn + "_portpelare", (0.12, 0.2, hal[2]), (x + ut * 0.05, hal[0] + s_ * (hal[1] / 2 + 0.1), hal[2] / 2), sten, avfasning=0.015)
    else:
        F.lada(namn + "_sockel", (0.1, L, 0.6), (x + ut * 0.04, yc, 0.3), sten, avfasning=0.01)
    # takfot med snö, tak och skorstenar
    if takfot:
        F.lada(namn + "_takfot", (0.45, L + 0.05, 0.32), (x + ut * 0.2, yc, hojd - 0.16), sten, avfasning=0.02)
        F.lada(namn + "_takfot_sno", (0.42, L, 0.07), (x + ut * 0.22, yc, hojd + 0.03), sno, avfasning=0.03)
        F.lada(namn + "_listverk", (0.16, L, 0.12), (x + ut * 0.07, yc, 0.6 + vh - 0.05), sten, avfasning=0.01)
        F.lada(namn + "_listverk_sno", (0.15, L, 0.04), (x + ut * 0.08, yc, 0.6 + vh + 0.03), sno, avfasning=0.015)
    # sadeltak (som ett prisma) med snö
    tak = F.lada(namn + "_tak", (djup * 0.72, L, 0.1), (x + sida * djup * 0.36, yc, hojd + 1.3), sno, rot=(0, -sida * 0.5, 0), avfasning=0.04)
    F.lada(namn + "_takkropp", (djup * 0.66, L - 0.02, 2.4), (x + sida * djup * 0.5, yc, hojd + 1.1), F.mat_enkel((0.05, 0.05, 0.055), 0.8), avfasning=0)
    for k in range(skorstenar):
        yy = y0 + L * (k + 0.5) / skorstenar + r.uniform(-1, 1)
        F.lada(namn + "_skorsten", (0.7, 0.9, 2.0), (x + sida * r.uniform(2.5, 4.0), yy, hojd + 2.4),
               F.mat_tegel((0.25, 0.14, 0.1), (0.35, 0.33, 0.3), 1, 0.7), avfasning=0.01)
        F.lada(namn + "_skorsten_sno", (0.74, 0.94, 0.08), (x + sida * 3.2, yy, hojd + 3.43), sno, avfasning=0.03)
    if skada > 0:
        # puts som fallit av (tegel bakom) och kulhål
        tegel = F.mat_tegel((0.3, 0.17, 0.12), (0.4, 0.38, 0.35), 1, 0.5)
        for _ in range(int(L * skada * 0.6)):
            w, h = r.uniform(0.4, 2.2), r.uniform(0.3, 1.4)
            F.lada(namn + "_putsbortfall", (0.012, w, h), (x + ut * 0.004, r.uniform(y0 + 0.5, y1 - 0.5), r.uniform(0.8, hojd - 1)),
                   tegel, avfasning=0)
        cen, rad, cen2, rad2 = [], [], [], []
        for _ in range(int(L * hojd * skada * 2.5)):
            yy = r.uniform(y0 + 0.2, y1 - 0.2)
            if r.random() < 0.5:     # skottsalvor i grupper
                zz = r.uniform(1.0, hojd * 0.6)
            else:
                zz = r.uniform(0.7, hojd - 0.6)
            for _ in range(r.randint(1, 5)):
                p = (x, yy + r.gauss(0, 0.25), zz + r.gauss(0, 0.25))
                rr = r.uniform(0.015, 0.05)
                cen.append(p); rad.append(rr)
                cen2.append(p); rad2.append(rr * r.uniform(1.8, 3.0))
        _skivor(F, namn + "_kulhalskant", cen2, F.mat_puts((0.55, 0.52, 0.47), 0.3, 6), ut, rad2, 0.006)
        _skivor(F, namn + "_kulhal", cen, F.mat_enkel((0.05, 0.045, 0.04), 0.9), ut, rad, 0.009)
    return hus


def _sandsack(F, namn, plats, rot_z, mat, sno=None):
    o = F.lada(namn, (0.62, 0.34, 0.17), plats, mat, rot=(0, 0, rot_z), avfasning=0.07)
    sub = o.modifiers.new("jämn", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    F._jamn(o)
    return o


def stralkastare(F, namn, plats, sikte, energi=4000, farg=(0.9, 0.95, 1.0), vinkel=55, mast=True):
    """Strålkastare (lampa i en låda) på en mast, riktad mot sikte."""
    g = F.grupp(namn)
    jarn = F.mat_lack((0.12, 0.13, 0.12), 0.5)
    d = []
    p = Vector(plats)
    if mast:
        d.append(F.cylinder(namn + "_mast", 0.08, p.z, (p.x, p.y, p.z / 2), jarn, radie2=0.05))
        d.append(F.lada(namn + "_tvarslå", (0.9, 0.08, 0.08), (p.x, p.y, p.z - 0.15), jarn))
    rikt = (Vector(sikte) - p).normalized()
    hus = F.cylinder(namn + "_hus", 0.22, 0.35, p + rikt * -0.1, jarn, radie2=0.26)
    hus.rotation_euler = rikt.to_track_quat("Z", "Y").to_euler()
    d.append(hus)
    glas = F.cylinder(namn + "_glas", 0.24, 0.02, p + rikt * 0.08, F.mat_ljus(farg, 60))
    glas.rotation_euler = hus.rotation_euler
    d.append(glas)
    d.append(F.ljus_spot(namn + "_ljus", tuple(p + rikt * 0.15), tuple(sikte), energi, farg, vinkel, 0.5, 0.15))
    F.koppla(d, g)
    return g


# ---------------------------------------------------------------------------
#  Checkpoint Charlie
# ---------------------------------------------------------------------------
def checkpoint(F):
    """Checkpoint Charlie, sett från den amerikanska sidan österut, natt med snöfall."""
    sno = F.mat_sno()
    gx0, gx1 = -6.0, 6.0           # körbanan
    tr = 3.0                       # trottoarernas bredd
    # gatan, trottoarer, kantsten, snövallar
    gata = F.lada("gatan", (gx1 - gx0, 90, 0.2), (0, 40, -0.1), F.mat_gata((0.06, 0.06, 0.065), 0.5, False, 0.75), avfasning=0)
    trott = F.mat_sten((0.32, 0.32, 0.33), 1.5, 0.8, 0.3)
    trott_v = F.lada("trottoar_v_fram", (tr, 17, 0.15), (gx0 - tr / 2, 0.5, 0.075), F.mat_gata((0.3, 0.3, 0.31), 0.3, False, 0.8), avfasning=0)
    F.lada("trottoar_v", (tr, 76, 0.15), (gx0 - tr / 2, 47.0, 0.075), F.mat_gata((0.3, 0.3, 0.31), 0.3, False, 0.8), avfasning=0)
    F.lada("trottoar_h", (tr, 90, 0.15), (gx1 + tr / 2, 40, 0.075), F.mat_gata((0.3, 0.3, 0.31), 0.3, False, 0.8), avfasning=0)
    for s, x in ((-1, gx0), (1, gx1)):
        F.lada("kantsten", (0.16, 90, 0.17), (x + s * 0.08, 40, 0.085), trott, avfasning=0.02)
        for k in range(9):
            y = -4 + k * 10 + random.Random(k).uniform(-1, 1)
            v = F.lada("snovall", (0.7, 9.0, 0.28), (x - s * 0.3, y + 4.5, 0.06), sno, avfasning=0.12)
            m = v.modifiers.new("ojamn", "DISPLACE"); m.strength = 0.08
            sub = v.modifiers.new("jämn", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    # vit mittlinje under snön, delvis synlig
    for k in range(10):
        F.lada("mittlinje", (0.12, 2.5, 0.005), (0.0, -2 + k * 5, 0.002), F.mat_enkel((0.55, 0.55, 0.5), 0.6), avfasning=0)

    # husen på båda sidor – mörka, fönstren igenspikade
    hx_v, hx_h = gx0 - tr, gx1 + tr
    puts1 = F.mat_puts((0.30, 0.29, 0.27), 0.35, 2)
    puts2 = F.mat_puts((0.27, 0.25, 0.22), 0.4, 2)
    puts3 = F.mat_puts((0.33, 0.31, 0.28), 0.35, 2)
    fasad(F, "hus_v1", hx_v, -6, 12, 15, -1, puts1, 5, seed=11, spikad=0.9, skada=0.3)
    fasad(F, "hus_v2", hx_v, 12, 26, 13, -1, puts2, 4, seed=12, spikad=0.9, skada=0.4)
    fasad(F, "hus_v3", hx_v, 26, 44, 16, -1, puts3, 5, seed=13, spikad=0.8, skada=0.3)
    fasad(F, "hus_h1", hx_h, -6, 9, 14, 1, puts2, 4, seed=21, spikad=0.9, skada=0.3)
    fasad(F, "hus_h2", hx_h, 9, 25, 16, 1, puts1, 5, seed=22, spikad=0.9, skada=0.35)
    fasad(F, "hus_h3", hx_h, 25, 44, 13, 1, puts3, 4, seed=23, spikad=0.8, skada=0.3)
    # långt bort i öst: husfasad tvärs över gatans slut, svagt upplyst
    fjarran = F.mat_puts((0.28, 0.27, 0.26), 0.3, 1)
    F.lada("fjarran_hus", (40, 2, 18), (0, 62, 9), fjarran, avfasning=0)
    rr = random.Random(5)
    for i in range(10):
        for j in range(4):
            if rr.random() < 0.12:
                F.lada("fjarran_fonster", (1.0, 0.1, 1.5), (-13 + i * 2.9, 60.95, 3 + j * 3.5), F.mat_ljus((1, 0.75, 0.45), 1.2), avfasning=0)

    # ---- den amerikanska kuren på refugen ----
    ky = 9.5
    F.lada("refug", (2.6, 7.0, 0.18), (0, ky, 0.09), F.mat_sten((0.35, 0.35, 0.34), 2, 0.8), avfasning=0.02)
    F.lada("refug_sno", (2.5, 6.9, 0.06), (0, ky, 0.2), sno, avfasning=0.03)
    kur = F.grupp("vaktkur")
    vitt = F.mat_lack((0.78, 0.78, 0.74), 0.55)
    ram = F.mat_lack((0.62, 0.62, 0.58), 0.5)
    kd = []
    KB, KD, KH = 1.9, 1.5, 2.3
    z0 = 0.18
    # väggar av vitmålade brädor: ihålig låda med fönsterhål + reglar
    stomme = F.lada("kur_stomme", (KB, KD, KH), (0, ky, z0 + KH / 2), vitt, avfasning=0.01)
    kd.append(stomme)
    F.hal(stomme, (0, ky, z0 + KH / 2), (KB - 0.1, KD - 0.1, KH - 0.1))
    for k in range(12):
        zp = z0 + 0.12 + k * 0.19
        if z0 + 0.95 < zp < z0 + 1.95:
            continue
        kd.append(F.lada("kur_panel", (KB + 0.01, KD + 0.01, 0.012), (0, ky, zp), ram, avfasning=0.002))
    # fönster på tre sidor; varmt ljus inifrån
    glas = F.mat_glas((0.85, 0.9, 0.9), 0.06, 0.15)
    for (pos, st) in [((0, ky - KD / 2, z0 + 1.45), (1.2, 0.3, 0.8)),
                      ((-KB / 2, ky, z0 + 1.45), (0.3, 0.9, 0.8)),
                      ((KB / 2, ky, z0 + 1.45), (0.3, 0.9, 0.8))]:
        F.hal(stomme, pos, st)
        gst = (st[0] if st[0] < 0.5 else 0.01, st[1] if st[1] < 0.5 else 0.01, st[2])
        g_ = F.lada("kur_glas", gst, pos, glas, avfasning=0)
        F.kartdold(g_)
        kd.append(g_)
        rx = (st[0] + 0.12 if st[0] > 0.5 else 0.08, st[1] + 0.12 if st[1] > 0.5 else 0.08, 0.06)
        kd.append(F.lada("kur_fonsterram", rx, (pos[0], pos[1], pos[2] + st[2] / 2), ram, avfasning=0.005))
        kd.append(F.lada("kur_fonsterram", rx, (pos[0], pos[1], pos[2] - st[2] / 2), ram, avfasning=0.005))
    # amerikansk militärpolis inne i kuren (hjälm), halvt bortvänd
    mp = F.figur("kur_mp", (0.3, ky + 0.15, z0), rot_z=0.5, hojd=1.8, rock=(0.17, 0.18, 0.12), hatt=False,
                 hud=(0.6, 0.43, 0.34), armar="ner", krage=False)
    hjalm = F.klot("kur_mp_hjalm", 0.135, (0, 0, 0), F.mat_lack((0.16, 0.17, 0.11), 0.6), skala=(1, 1.08, 0.75))
    hjalm.location = (0.3, ky + 0.15, z0 + 1.76)
    band = F.cylinder("kur_mp_hjalmband", 0.137, 0.035, (0.3, ky + 0.15, z0 + 1.76), F.mat_lack((0.8, 0.8, 0.78), 0.4))
    band.scale = (1, 1.08, 1)
    kd += [mp, hjalm, band]
    # skrivpulpet och telefon inne
    kd.append(F.lada("kur_pulpet", (1.2, 0.4, 0.08), (0, ky - KD / 2 + 0.3, z0 + 1.0), F.mat_tra((0.2, 0.12, 0.06), 2, 0.5), avfasning=0.01))
    # dörr på baksidan (östsidan) syns inte; tak med överhäng och snö
    kd.append(F.lada("kur_tak", (KB + 0.5, KD + 0.5, 0.12), (0, ky, z0 + KH + 0.06), vitt, avfasning=0.02))
    kd.append(F.lada("kur_tak_sno", (KB + 0.45, KD + 0.45, 0.12), (0, ky, z0 + KH + 0.17), sno, avfasning=0.05))
    # skylt på taket
    kfil = _bildfil("checkpoint_kurskylt.png", _textur_kurskylt)
    kd.append(_bildplan(F, "kur_skylt", kfil, (1.9, 0.34), (0, ky - KD / 2 - 0.2, z0 + KH + 0.45), (math.pi / 2, 0, 0)))
    for s in (-1, 1):
        kd.append(F.lada("kur_skylt_stod", (0.04, 0.04, 0.5), (s * 0.85, ky - KD / 2 - 0.18, z0 + KH + 0.3), ram))
    kd.append(F.lada("kur_skylt_sno", (1.9, 0.08, 0.04), (0, ky - KD / 2 - 0.2, z0 + KH + 0.64), sno, avfasning=0.015))
    # lampor på taket (strålkastare mot väst och öst)
    F.koppla(kd, kur)
    F.ljus_punkt("kur_inne", (-0.3, ky - 0.2, z0 + 2.0), 120, (1, 0.8, 0.5), 0.1)
    # sandsäckar runt kuren
    sack = F.mat_tyg((0.36, 0.32, 0.22), 0.1, 60)
    sackar = []
    rs = random.Random(3)
    for lag in range(4):
        z = z0 + 0.09 + lag * 0.16
        # framsidan (mot väst)
        for i in range(5):
            x = -1.25 + i * 0.62 + (0.31 if lag % 2 else 0)
            if x > 1.3:
                continue
            sackar.append(_sandsack(F, "sandsack", (x, ky - KD / 2 - 0.45, z), rs.uniform(-0.05, 0.05), sack))
        for s in (-1, 1):
            for i in range(3):
                y = ky - KD / 2 - 0.2 + i * 0.62 + (0.31 if lag % 2 else 0)
                sackar.append(_sandsack(F, "sandsack", (s * (KB / 2 + 0.3), y, z), math.pi / 2 + rs.uniform(-0.05, 0.05), sack))
    sackar.append(F.lada("sandsack_sno", (2.6, 0.36, 0.06), (0, ky - KD / 2 - 0.45, z0 + 0.73), sno, avfasning=0.03))
    for s in (-1, 1):
        sackar.append(F.lada("sandsack_sno", (0.36, 1.7, 0.06), (s * (KB / 2 + 0.3), ky - KD / 2 + 0.4, z0 + 0.73), sno, avfasning=0.03))
    F.koppla(sackar, kur)
    F.yta(kur, "vaktkur")

    # flaggstång och amerikansk flagga vid kurens vänstra hörn
    fstang = F.cylinder("flaggstang", 0.035, 6.0, (-1.45, ky - 1.2, 3.18), F.mat_metall((0.7, 0.7, 0.7), 0.3), radie2=0.025)
    F.klot("flaggknopp", 0.06, (-1.45, ky - 1.2, 6.2), F.mat_metall((0.75, 0.6, 0.3), 0.3))
    ffil = _bildfil("checkpoint_flagga.png", _textur_flagga)
    fl = _bildplan(F, "flagga", ffil, (1.6, 0.85), (-1.45 - 0.82, ky - 1.2, 5.65), (math.pi / 2, 0, 0), 0.8)
    bpy.ops.object.select_all(action="DESELECT")
    fl.select_set(True); bpy.context.view_layer.objects.active = fl
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=20)
    bpy.ops.object.mode_set(mode="OBJECT")
    w = fl.modifiers.new("vaj", "WAVE")
    w.use_normal = False; w.use_x = True; w.use_y = False
    w.height = 0.06; w.width = 0.5; w.speed = 0; w.time_offset = -10
    w.start_position_x = 0.8
    fl.rotation_euler = (math.pi / 2, 0, 0.35)
    fl.location = (-1.45 - 0.78 * math.cos(0.35), ky - 1.2 - 0.78 * math.sin(0.35), 5.65)
    F.yta(fl, "vaktkur")
    F.yta(fstang, "vaktkur")

    # ---- skylten "YOU ARE LEAVING THE AMERICAN SECTOR" ----
    sk = F.grupp("skylt")
    sfil = _bildfil("checkpoint_skylt.png", _textur_skylt)
    SW, SH = 3.4, 2.12
    sx, sy, sz = 3.0, 5.0, 1.4 + SH / 2
    rotz = 0.3
    sd = [_bildplan(F, "skylt_bild", sfil, (SW, SH), (0, -0.04, 0), (math.pi / 2, 0, 0), 0.55)]
    jarn = F.mat_lack((0.2, 0.2, 0.19), 0.5)
    sd.append(F.lada("skylt_skiva", (SW + 0.08, 0.05, SH + 0.08), (0, 0, 0), jarn, avfasning=0.01))
    for s in (-1, 1):
        sd.append(F.lada("skylt_stolpe", (0.1, 0.1, sz + SH / 2), (s * (SW / 2 - 0.3), 0.08, (-sz + SH / 2) / 2 + 0.15), jarn))
    sd.append(F.lada("skylt_sno", (SW + 0.06, 0.1, 0.06), (0, -0.01, SH / 2 + 0.06), sno, avfasning=0.02))
    F.koppla(sd, sk)
    sk.location = (sx, sy, sz)
    sk.rotation_euler = (0, 0, rotz)
    F.yta(sk, "skylt")
    # lampa ovanför skylten
    stralkastare(F, "skyltlampa", (sx - 0.3, sy - 1.6, sz + SH / 2 + 0.7), (sx, sy, sz - 0.2), energi=900, vinkel=70, mast=False)

    # ---- strålkastare: master på båda sidor som lyser upp kontrollplatsen ----
    stralkastare(F, "stralk_v", (-5.6, 11.0, 7.5), (-0.5, 9, 0), energi=9000, vinkel=60)
    stralkastare(F, "stralk_h", (5.2, 12.5, 7.5), (0, 9, 0), energi=7000, vinkel=60)
    stralkastare(F, "stralk_kur", (0.6, ky - 0.4, z0 + KH + 0.35), (0, -3, 0), energi=2500, vinkel=70, mast=False)
    stralkastare(F, "stralk_kur_o", (-0.6, ky + 0.4, z0 + KH + 0.35), (0, 20, 0), energi=2500, vinkel=70, mast=False)

    # ---- östsidan: betongblock i sicksack, rödvit bom, vakttorn, vakt ----
    betong = F.mat_sten((0.42, 0.41, 0.39), 2.5, 0.85, 0.4)
    for i, (x, y) in enumerate([(-3.6, 22.4), (2.8, 24.0), (-2.4, 25.6), (3.6, 27.2)]):
        F.lada("betongblock", (4.6 if i % 2 else 5.2, 0.8, 1.3), (x, y, 0.65), betong, rot=(0, 0, random.Random(i).uniform(-0.04, 0.04)), avfasning=0.03)
        F.lada("betongblock_sno", (4.5 if i % 2 else 5.1, 0.75, 0.07), (x, y, 1.32), sno, rot=(0, 0, random.Random(i).uniform(-0.04, 0.04)), avfasning=0.03)
    F.ljus_spot("block_ljus", (0.5, 20.5, 6.0), (0, 24.8, 0.6), 2500, (1.0, 0.88, 0.65), 60, 0.5, 0.2)
    by = 19.5
    bom = F.grupp("bom")
    rod = F.mat_lack((0.55, 0.04, 0.03), 0.35)
    vit = F.mat_lack((0.8, 0.8, 0.76), 0.35)
    bd = []
    bl = 9.0
    nseg = 12
    for i in range(nseg):
        x = -5.4 + bl * (i + 0.5) / nseg
        bd.append(F.lada("bom_seg", (bl / nseg, 0.13, 0.13), (x, by, 1.05), rod if i % 2 else vit, avfasning=0.01))
    bd.append(F.lada("bom_post", (0.35, 0.35, 1.1), (-5.8, by, 0.55), F.mat_lack((0.3, 0.3, 0.28), 0.5), avfasning=0.02))
    bd.append(F.lada("bom_motvikt", (0.8, 0.35, 0.35), (-6.4, by, 1.05), F.mat_lack((0.25, 0.25, 0.23), 0.5), avfasning=0.03))
    bd.append(F.lada("bom_stod", (0.15, 0.15, 1.0), (3.75, by, 0.5), rod, avfasning=0.01))
    bd.append(F.lada("bom_skylt", (0.5, 0.02, 0.5), (-0.5, by - 0.08, 1.05), F.mat_lack((0.8, 0.8, 0.76), 0.4), rot=(0, math.pi / 4, 0)))
    bd.append(_proxy(F, "bom_klickyta", (9.6, 0.3, 1.0), (-1.0, by, 0.7)))
    F.koppla(bd, bom)
    F.yta(bom, "utgang:ö")
    # lampa över bommen (östlig, lite gulare)
    F.lyktstolpe("bomlykta", (4.6, by - 0.6, 0.15), 4.2, energi=500, farg=(1.0, 0.85, 0.6))
    F.ljus_spot("bom_ljus", (-2.0, by - 2.5, 6), (-2.2, by + 0.5, 0), 3000, (0.95, 0.95, 1.0), 50, 0.5, 0.2)
    # östtyskt kontrollhus bakom bommen
    F.lada("ddr_barack", (7, 4, 3.0), (-3.5, 38, 1.5), F.mat_puts((0.4, 0.4, 0.37), 0.3, 2), avfasning=0.02)
    F.lada("ddr_barack_tak", (7.4, 4.4, 0.15), (-3.5, 38, 3.08), sno, avfasning=0.04)
    for i in range(3):
        F.lada("ddr_barack_fonster", (1.1, 0.05, 0.8), (-5.5 + i * 2.0, 35.98, 1.7), F.mat_ljus((0.85, 0.9, 1.0), 1.8), avfasning=0)
    # vakttornet
    torn = F.grupp("vakttorn")
    td = [F.lada("torn_skaft", (1.3, 1.3, 8.0), (0, 0, 4.0), betong, avfasning=0.02),
          F.lada("torn_hytt", (2.4, 2.4, 0.9), (0, 0, 8.45), betong, avfasning=0.02),
          F.lada("torn_glas", (2.3, 2.3, 1.1), (0, 0, 9.45), F.mat_enkel((0.03, 0.035, 0.04), 0.1), avfasning=0.01),
          F.lada("torn_tak", (2.8, 2.8, 0.2), (0, 0, 10.1), betong, avfasning=0.02),
          F.lada("torn_tak_sno", (2.7, 2.7, 0.1), (0, 0, 10.24), sno, avfasning=0.04),
          F.lada("torn_ljusfonster", (0.9, 0.02, 0.6), (-0.4, -1.16, 9.45), F.mat_ljus((0.9, 0.95, 1.0), 2.0), avfasning=0)]
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            td.append(F.lada("torn_hornpost", (0.1, 0.1, 1.1), (sx_ * 1.12, sy_ * 1.12, 9.45), betong, avfasning=0.005))
    F.koppla(td, torn)
    torn.location = (-5.2, 34, 0.15)
    F.ljus_spot("torn_belysning", (-1.5, 30, 7), (-5.2, 34, 6.0), 3500, (0.9, 0.93, 1.0), 40, 0.5, 0.2)
    stralkastare(F, "torn_strålkastare", (-4.0, 32.8, 10.6), (-1.5, by, 0), energi=12000, vinkel=28, mast=False)

    # östtysk gränsvakt vid bommen: gråblå uniform, skärmmössa, gevär över axeln
    vakt = gransvakt(F, "grensvakt", (-2.9, by + 0.8, 0), rot_z=-0.35)
    F.koppla([_proxy(F, "vakt_klickyta", (1.5, 0.6, 2.3), (-2.9, by + 0.8, 1.05))], vakt)
    F.yta(vakt, "grensvakt")

    # ---- förgrunden till vänster: trottoaren västerut med gatuskylt ----
    gs = F.grupp("gatuskylt")
    gfil = _bildfil("checkpoint_friedrichstrasse.png", _textur_gatuskylt)
    stolpe = F.cylinder("gatuskylt_stolpe", 0.04, 3.0, (0, 0, 1.5), F.mat_lack((0.12, 0.13, 0.12), 0.5))
    plat = F.lada("gatuskylt_platt", (1.42, 0.03, 0.33), (0, 0, 2.75), F.mat_lack((0.1, 0.1, 0.1), 0.5), avfasning=0.005)
    bild1 = _bildplan(F, "gatuskylt_bild", gfil, (1.4, 0.31), (0, -0.02, 2.75), (math.pi / 2, 0, 0), 0.5)
    bild2 = _bildplan(F, "gatuskylt_bild2", gfil, (1.4, 0.31), (0, 0.02, 2.75), (math.pi / 2, 0, math.pi), 0.5)
    snok = F.lada("gatuskylt_sno", (1.4, 0.05, 0.03), (0, 0, 2.93), sno, avfasning=0.01)
    F.koppla([stolpe, plat, bild1, bild2, snok], gs)
    gs.location = (gx0 - 0.45, 6.0, 0.15)
    gs.rotation_euler = (0, 0, 0.3)
    F.ljus_punkt("gatuskylt_ljus", (gx0 + 0.6, 4.6, 3.6), 40, (0.9, 0.93, 1.0), 0.3)
    F.koppla([gs], trott_v)
    F.yta(trott_v, "utgang:v")
    # brandpost/papperskorg för skala
    F.cylinder("papperskorg", 0.2, 0.7, (gx0 - 2.2, 7.5, 0.5), F.mat_lack((0.14, 0.16, 0.12), 0.6))
    F.cylinder("papperskorg_sno", 0.21, 0.06, (gx0 - 2.2, 7.5, 0.88), sno)

    # ---- atmosfär ----
    F.varld((0.006, 0.008, 0.014), 1.0)
    F.ljus_sol("natthimmel", (0.3, 0.6, -1), 0.03, (0.6, 0.7, 1.0), 10)
    F.dimma((40, 80, 18), (0, 36, 9), 0.009, (0.8, 0.83, 0.9), anisotropi=0.45)
    kam = (-2.5, -4.0, 1.62)
    snofall(F, kam, (-9, 9), (-1.5, 34), (0.8, 11), antal=6500, storlek=0.016, seed=4, ljus=0.2)
    F.kamera(kam, (0.5, 20, 2.6), 24)
    F.exponering(0.0)
    return {}


def gransvakt(F, namn, plats, rot_z=0.0):
    """Östtysk gränsvakt: gråblå uniformsrock, skärmmössa, gevär (en stav) över höger axel."""
    hojd = 1.8
    k = hojd / 1.78
    g = F.figur(namn + "_kropp", (0, 0, 0), 0.0, hojd, rock=(0.2, 0.23, 0.26), hatt=False, hud=(0.55, 0.4, 0.32),
                har=(0.1, 0.08, 0.06), handskar=True, krage=True, byxor=(0.14, 0.16, 0.18), armar="ner", rocklangd=1.1)
    hc = Vector((0, -0.01 * k, 1.68 * k))
    uni = F.mat_tyg((0.2, 0.23, 0.26), 0.1, 300)
    svart = F.mat_lack((0.02, 0.02, 0.02), 0.25)
    d = [F.cylinder(namn + "_mossa", 0.098 * k, 0.07 * k, hc + Vector((0, 0.005, 0.085 * k)), uni, radie2=0.11 * k, sidor=32),
         F.cylinder(namn + "_mossa_topp", 0.125 * k, 0.03 * k, hc + Vector((0, 0.012, 0.128 * k)), uni, radie2=0.12 * k, sidor=32),
         F.cylinder(namn + "_mossa_band", 0.1 * k, 0.025 * k, hc + Vector((0, 0.005, 0.068 * k)), F.mat_tyg((0.05, 0.06, 0.06), 0.1), sidor=32)]
    d[1].scale = (1, 1.12, 1)
    skarm = F.cylinder(namn + "_skarm", 0.07 * k, 0.008, hc + Vector((0, -0.085 * k, 0.06 * k)), svart, sidor=24)
    skarm.scale = (1.1, 0.75, 1)
    skarm.rotation_euler = (0.25, 0, 0)
    d.append(skarm)
    d.append(F.klot(namn + "_kokard", 0.012 * k, hc + Vector((0, -0.1 * k, 0.1 * k)), F.mat_metall((0.7, 0.6, 0.3), 0.3)))
    # gevär över höger axel (kolv nere bak, pipan uppåt)
    a = Vector((0.2 * k, 0.12, 0.85 * k))
    b = Vector((0.27 * k, 0.03, 1.9 * k))
    mitt = (a + b) / 2
    gev = F.cylinder(namn + "_gevar", 0.018, (b - a).length, mitt, F.mat_lack((0.04, 0.035, 0.03), 0.4))
    gev.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    d.append(gev)
    kolv = F.lada(namn + "_kolv", (0.05, 0.12, 0.3), a + (b - a).normalized() * 0.1, F.mat_tra((0.18, 0.1, 0.05), 2, 0.5), avfasning=0.015)
    kolv.rotation_euler = gev.rotation_euler
    d.append(kolv)
    rem = F.lada(namn + "_rem", (0.03, 0.02, 0.62), Vector((0.1 * k, -0.11, 1.18 * k)), F.mat_lader((0.08, 0.06, 0.04)), rot=(0, -0.45, 0), avfasning=0.003)
    d.append(rem)
    # bälte
    d.append(F.cylinder(namn + "_balte", 0.175 * k, 0.05, Vector((0, 0.0, 1.0 * k)), F.mat_lader((0.06, 0.05, 0.04), 0.4), sidor=32))
    d[-1].scale = (1, 0.75, 1)
    F.koppla(d, g)
    top = F.grupp(namn)
    F.koppla([g], top)
    top.location = plats
    top.rotation_euler = (0, 0, rot_z)
    return top


# ---------------------------------------------------------------------------
#  Friedrichstraße i Östberlin
# ---------------------------------------------------------------------------
def ostberlin(F):
    """Friedrichstraße i Östberlin en eftermiddagsskymning i januari, snö."""
    sno = F.mat_sno()
    gx0, gx1 = -6.0, 6.0
    tr = 3.0
    # gatan: kullersten med snö; förgrunden (mot väst) är en egen bit
    gmat = F.mat_gata((0.08, 0.08, 0.085), 0.5, True, 0.55)
    fram = F.lada("gata_fram", (gx1 - gx0 + 2 * tr, 7, 0.2), (0, 0.5, -0.1), gmat, avfasning=0)
    F.yta(fram, "utgang:v")
    F.lada("gatan", (gx1 - gx0, 80, 0.2), (0, 44, -0.1), gmat, avfasning=0)
    tmat = F.mat_gata((0.28, 0.28, 0.27), 0.3, False, 0.8)
    F.lada("trottoar_v", (tr, 80, 0.15), (gx0 - tr / 2, 44, 0.075), tmat, avfasning=0)
    F.lada("trottoar_h", (tr, 80, 0.15), (gx1 + tr / 2, 44, 0.075), tmat, avfasning=0)
    kant = F.mat_sten((0.35, 0.35, 0.34), 1.5, 0.8, 0.3)
    for s, x in ((-1, gx0), (1, gx1)):
        F.lada("kantsten", (0.16, 80, 0.17), (x + s * 0.08, 44, 0.085), kant, avfasning=0.02)
        F.lada("kantsten_fram", (0.16, 7, 0.17), (x + s * 0.08, 0.5, 0.085), kant, avfasning=0.02)
        for k in range(10):
            y = -3 + k * 8 + random.Random(k + 7).uniform(-1, 1)
            v = F.lada("snovall", (0.8, 7.5, 0.35), (x - s * 0.32, y + 4, 0.08), sno, avfasning=0.15)
            m = v.modifiers.new("ojamn", "DISPLACE"); m.strength = 0.1
            sub = v.modifiers.new("jämn", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
            # smutsig snö: grå fläckar
    # spårvagnsspår (två spår i gatans mitt)
    rals = F.mat_metall((0.45, 0.45, 0.47), 0.25, rost=0.3)
    for c in (-1.5, 1.5):
        for s in (-1, 1):
            F.lada("spar", (0.07, 84, 0.02), (c + s * 0.72, 42, 0.01), rals, avfasning=0.005)
            F.lada("sparfara", (0.03, 84, 0.021), (c + s * 0.72 - s * 0.04, 42, 0.01), F.mat_enkel((0.02, 0.02, 0.02), 0.7), avfasning=0)
    # kontaktledningar
    tradmat = F.mat_metall((0.15, 0.15, 0.15), 0.4)
    for c in (-1.5, 1.5):
        F.cylinder("kontakttrad", 0.006, 80, (c, 42, 6.0), tradmat, rot=(math.pi / 2, 0, 0), sidor=6)
    for k in range(6):
        y = 6 + k * 12
        F.cylinder("spanntrad", 0.006, 18, (0, y, 6.05), tradmat, rot=(0, math.pi / 2, 0), sidor=6)

    hx_v, hx_h = gx0 - tr, gx1 + tr
    puts = [F.mat_puts((0.36, 0.34, 0.31), 0.4, 2), F.mat_puts((0.31, 0.3, 0.28), 0.45, 2),
            F.mat_puts((0.40, 0.37, 0.32), 0.4, 2), F.mat_puts((0.29, 0.29, 0.29), 0.45, 2)]
    # vänster sida: hus med portgång
    fasad(F, "hus_v0", hx_v, -6, 11, 16, -1, puts[1], 5, seed=31, spikad=0.0, skada=0.8, ljusa=[(3, 1)])
    port_y = 15.0
    fasad(F, "hus_v1", hx_v, 11, 20, 15, -1, puts[0], 5, seed=32, spikad=0.0, skada=1.0, ljusa=[(2, 0)],
          hal=(port_y, 2.8, 3.3))
    fasad(F, "hus_v2", hx_v, 20, 32, 17, -1, puts[2], 5, seed=33, spikad=0.1, skada=0.8, ljusa=[(4, 2), (1, 3)])
    fasad(F, "hus_v3", hx_v, 32, 50, 15, -1, puts[3], 5, seed=34, spikad=0.1, skada=0.6, ljusa=[(2, 4)])
    # höger sida: kaféet i bottenvåningen
    kafe_y0, kafe_y1 = 12.0, 21.0
    fasad(F, "hus_h0", hx_h, -6, 12.0, 16, 1, puts[3], 5, seed=41, spikad=0.0, skada=0.7)
    fasad(F, "hus_h1", hx_h, kafe_y0, kafe_y1, 16, 1, puts[2], 5, seed=42, spikad=0.0, skada=0.6, bottenvaning="inget",
          ljusa=[(3, 2)], utelamna=[(1, 1)])
    fasad(F, "hus_h2", hx_h, 21.0, 35, 15, 1, puts[0], 5, seed=43, spikad=0.1, skada=0.8, ljusa=[(2, 1)])
    fasad(F, "hus_h3", hx_h, 35, 50, 17, 1, puts[1], 5, seed=44, spikad=0.1, skada=0.6, ljusa=[(3, 3), (1, 0)])
    # gatans slut: en fasad på avstånd
    F.lada("fjarran_hus", (40, 2, 20), (0, 66, 10), F.mat_puts((0.3, 0.3, 0.3), 0.3, 1), avfasning=0)
    rr = random.Random(9)
    for i in range(12):
        for j in range(5):
            if rr.random() < 0.15:
                F.lada("fjarran_fonster", (1.0, 0.1, 1.4), (-15 + i * 2.7, 64.95, 2.5 + j * 3.4), F.mat_ljus((1, 0.75, 0.45), 1.0), avfasning=0)

    # ---- kaféet ----
    ut = -1
    fx = hx_h
    varmt = (1.0, 0.7, 0.4)
    trmat = F.mat_lack((0.12, 0.07, 0.04), 0.4)
    # två immiga skyltfönster och dörren mellan dem
    ykaf = [13.7, 19.1]
    for i, y in enumerate(ykaf):
        F.lada("kafe_inne", (0.05, 2.6, 1.9), (fx + 0.35, y, 1.65), F.mat_ljus(varmt, 4.0), avfasning=0)
        ig = F.mat_glas((0.95, 0.92, 0.88), 0.22, 0.25)
        g_ = F.lada("kafe_glas", (0.012, 2.6, 1.9), (fx - 0.02, y, 1.65), ig, avfasning=0)
        F.kartdold(g_)
        # caféstorlekens gardin (nedre halvan)
        F.lada("kafe_gardin", (0.01, 2.5, 0.75), (fx + 0.05, y, 1.05), F.mat_tyg((0.75, 0.68, 0.55), 0.3, 300), avfasning=0)
        F.lada("kafe_gardinstang", (0.02, 2.6, 0.02), (fx + 0.04, y, 1.44), F.mat_metall((0.6, 0.5, 0.3), 0.3), avfasning=0)
        for s in (-1, 1):
            F.lada("kafe_ram", (0.08, 0.1, 2.0), (fx - 0.03, y + s * 1.33, 1.65), trmat, avfasning=0.008)
        F.lada("kafe_ram", (0.08, 2.76, 0.1), (fx - 0.03, y, 2.65), trmat, avfasning=0.008)
        F.lada("kafe_bleck", (0.2, 2.8, 0.08), (fx - 0.08, y, 0.66), F.mat_sten((0.4, 0.39, 0.36), 2, 0.8), avfasning=0.01)
        F.lada("kafe_bleck_sno", (0.16, 2.7, 0.05), (fx - 0.09, y, 0.72), sno, avfasning=0.02)
        F.ljus_yta("kafe_sken", (fx + 0.3, y, 1.8), (fx - 5, y, 0.0), (2.4, 1.6), 450, varmt)
        # suddiga silhuetter av gäster bakom imman
        F.klot("kafe_gast", 0.25, (fx + 0.3, y + 0.5 - i, 1.5), F.mat_enkel((0.08, 0.05, 0.03), 0.9), skala=(0.3, 1.0, 1.6))
    # dörren
    dy = 16.4
    dorr = F.grupp("kafe_dorr")
    dd = [F.lada("kafe_dorrblad", (0.06, 1.0, 2.2), (fx - 0.06, dy, 1.25), trmat, avfasning=0.01),
          F.lada("kafe_dorrglas", (0.07, 0.7, 1.1), (fx - 0.065, dy, 1.6), F.mat_ljus(varmt, 4.0), avfasning=0.005),
          F.lada("kafe_dorrkarm", (0.12, 1.2, 0.1), (fx - 0.05, dy, 2.4), trmat, avfasning=0.01),
          F.cylinder("kafe_dorrhandtag", 0.012, 0.35, (fx - 0.12, dy - 0.38, 1.15), F.mat_metall((0.7, 0.6, 0.35), 0.25)),
          F.lada("kafe_trappsteg", (0.5, 1.3, 0.16), (fx - 0.25, dy, 0.23), F.mat_sten((0.38, 0.37, 0.35), 2, 0.8), avfasning=0.01),
          F.lada("kafe_trapp_sno", (0.3, 1.2, 0.03), (fx - 0.35, dy, 0.32), sno, avfasning=0.01)]
    for s in (-1, 1):
        dd.append(F.lada("kafe_dorrkarm", (0.12, 0.1, 2.45), (fx - 0.05, dy + s * 0.55, 1.22), trmat, avfasning=0.01))
    F.koppla(dd, dorr)
    F.yta(dorr, "utgang:in")
    F.ljus_punkt("kafe_dorrljus", (fx - 0.7, dy, 2.7), 25, varmt, 0.1)
    # neonskylten CAFÉ, ut från fasaden ovanför dörren
    neon = F.grupp("kafe_neon")
    nd = [F.lada("neon_lada", (2.0, 0.16, 0.62), (0, 0, 0), F.mat_lack((0.08, 0.08, 0.08), 0.5), avfasning=0.02),
          F.text("neon_text", "CAFÉ", (0, -0.09, -0.01), 0.5, F.mat_ljus((1.0, 0.95, 0.78), 12), (math.pi / 2, 0, 0), 0.01,
                 typsnitt=FONT_B),
          F.text("neon_text2", "CAFÉ", (0, 0.09, -0.01), 0.5, F.mat_ljus((1.0, 0.95, 0.78), 12), (math.pi / 2, 0, math.pi), 0.01,
                 typsnitt=FONT_B),
          F.lada("neon_sno", (2.0, 0.15, 0.04), (0, 0, 0.33), sno, avfasning=0.015),
          F.lada("neon_arm", (0.1, 0.05, 0.05), (1.05, 0, 0.2), F.mat_metall((0.3, 0.3, 0.3), 0.4))]
    F.koppla(nd, neon)
    neon.location = (fx - 1.1, dy, 3.1)
    F.ljus_punkt("neon_ljus", (fx - 0.85, dy - 0.4, 3.0), 18, (1.0, 0.93, 0.75), 0.3)
    # skylt längs fasaden ovanför fönstren
    ho = _bildfil("ostberlin_ho.png", _textur_ho)
    _bildplan(F, "ho_skylt", ho, (5.0, 0.6), (fx - 0.02, 24.5, 3.0), (math.pi / 2, 0, -math.pi / 2), 0.8)

    # ---- fönstret en trappa upp med röd pelargon ----
    pel = F.grupp("pelargon")
    py, pz = 16.5, 0.6 + (16 - 0.6) / 5 * 1.5 + 0.1
    pb, ph = 1.15, 1.6
    pd = [F.lada("pel_insida", (0.05, pb, ph), (fx + 0.45, py, pz), F.mat_ljus((1.0, 0.72, 0.45), 0.35), avfasning=0),
          F.lada("pel_smyg_o", (0.5, pb + 0.1, 0.08), (fx + 0.2, py, pz + ph / 2), F.mat_puts((0.35, 0.33, 0.3), 0.3, 3), avfasning=0),
          F.lada("pel_insidebank", (0.4, pb, 0.05), (fx + 0.25, py, pz - ph / 2 + 0.05), F.mat_lack((0.6, 0.58, 0.52), 0.5), avfasning=0.005)]
    ram = F.mat_lack((0.55, 0.53, 0.48), 0.5)
    for s in (-1, 0, 1):
        pd.append(F.lada("pel_ram", (0.06, 0.06, ph), (fx + 0.05, py + s * (pb / 2 - 0.03), pz), ram, avfasning=0.004))
    for zz in (-ph / 2 + 0.03, ph * 0.18, ph / 2 - 0.03):
        pd.append(F.lada("pel_ram", (0.06, pb, 0.06), (fx + 0.05, py, pz + zz), ram, avfasning=0.004))
    gl = F.lada("pel_glas", (0.01, pb - 0.08, ph - 0.08), (fx + 0.03, py, pz), F.mat_glas((0.9, 0.93, 0.93), 0.04, 0.12), avfasning=0)
    F.kartdold(gl)
    # krukan och plantan
    kz = pz - ph / 2 + 0.08
    pd.append(F.cylinder("pel_kruka", 0.1, 0.18, (fx + 0.22, py - 0.15, kz + 0.09), F.mat_puts((0.5, 0.2, 0.1), 0.2, 8), radie2=0.13))
    blad = F.mat_tyg((0.06, 0.18, 0.05), 0.2, 80)
    blom = F.mat_enkel((0.9, 0.02, 0.015), 0.6)
    rp = random.Random(4)
    for i in range(16):
        pd.append(F.klot("pel_blad", rp.uniform(0.05, 0.08), (fx + 0.22 + rp.uniform(-0.1, 0.08), py - 0.15 + rp.uniform(-0.2, 0.2),
                                                                  kz + 0.26 + rp.uniform(-0.06, 0.12)), blad, skala=(1, 1, 0.45), delning=2))
    for i in range(7):
        c = Vector((fx + 0.12 + rp.uniform(-0.08, 0.04), py - 0.15 + rp.uniform(-0.22, 0.22), kz + 0.38 + rp.uniform(-0.04, 0.12)))
        for j in range(5):
            pd.append(F.klot("pel_blomma", 0.042, c + Vector((rp.uniform(-0.03, 0.03), rp.uniform(-0.035, 0.035), rp.uniform(-0.02, 0.03))), blom, delning=2))
    pd.append(F.lada("pel_bleck", (0.2, pb + 0.2, 0.06), (fx - 0.1, py, pz - ph / 2 - 0.03), F.mat_sten((0.4, 0.39, 0.36), 2, 0.85), avfasning=0.01))
    pd.append(F.lada("pel_bleck_sno", (0.18, pb + 0.12, 0.05), (fx - 0.11, py, pz - ph / 2 + 0.02), sno, avfasning=0.02))
    F.koppla(pd, pel)
    F.koppla([_proxy(F, "pel_klickyta", (0.3, pb + 0.9, ph + 0.7), (fx - 0.1, py, pz))], pel)
    F.yta(pel, "pelargon")
    F.ljus_punkt("pel_ljus", (fx + 0.1, py + 0.3, pz + 0.7), 4, (1.0, 0.8, 0.6), 0.1)
    # hål i fasaden bakom fönstret (så att insidan syns)
    hus_h1 = bpy.data.objects["hus_h1"]
    F.hal(hus_h1, (fx + 0.3, py, pz), (0.62, pb, ph))
    for y in ykaf:
        F.hal(hus_h1, (fx + 0.2, y, 1.65), (0.42, 2.6, 1.9))
    F.hal(hus_h1, (fx + 0.1, dy, 1.25), (0.25, 1.0, 2.2))

    # ---- portgången till vänster med mannen i läderrocken ----
    F.ljus_punkt("portgang_lampa", (hx_v - 1.6, port_y - 0.3, 3.0), 25, (1.0, 0.75, 0.45), 0.05)
    F.klot("portgang_glodlampa", 0.04, (hx_v - 1.6, port_y - 0.3, 3.05), F.mat_ljus((1.0, 0.75, 0.45), 20))
    F.lada("portgang_gard", (0.05, 2.2, 3.0), (hx_v - 7.9, port_y, 1.5), F.mat_puts((0.4, 0.37, 0.32), 0.4, 2), avfasning=0)
    F.lada("portgang_golv", (8, 2.4, 0.1), (hx_v - 4, port_y, 0.05), F.mat_gata((0.15, 0.15, 0.15), 0.3, True, 0.3), avfasning=0)
    bev = F.figur("bevakare", (hx_v - 0.12, port_y + 0.75, 0.15), rot_z=1.0, hojd=1.82,
                  rock=(0.025, 0.022, 0.02), hatt=True, hattfarg=(0.04, 0.04, 0.04), armar="fickor", rocklangd=1.25,
                  krage=True, hud=(0.5, 0.36, 0.28), huvudvridning=0.25)
    # läderrock: byt rockmaterialet mot blankt läder
    lader = F.mat_lader((0.03, 0.025, 0.02), 0.3)
    for o in F._med_barn(bev):
        if o.name.startswith("bevakare_rock") or o.name.startswith("bevakare_krage") or o.name.startswith("bevakare_ficklock"):
            o.data.materials.clear(); o.data.materials.append(lader)
    F.koppla([_proxy(F, "bevakare_klickyta", (0.7, 1.4, 2.2), (hx_v - 0.1, port_y + 0.6, 1.2))], bev)
    F.yta(bev, "bevakare")
    F.lager(bev, "bevakare")

    # ---- spårvagnshållplatsen (vänster trottoar) och en väntande spårvagn ----
    hp = F.grupp("hallplats")
    hfil = _bildfil("ostberlin_haltestelle.png", _textur_haltestelle)
    stolpe = F.cylinder("hp_stolpe", 0.045, 3.2, (0, 0, 1.6), F.mat_lack((0.15, 0.18, 0.15), 0.5))
    sk1 = _bildplan(F, "hp_skylt", hfil, (0.85, 1.22), (0, -0.05, 2.75), (math.pi / 2, 0, 0), 0.5)
    sk2 = F.lada("hp_skylt_bak", (0.87, 0.02, 1.24), (0, -0.03, 2.75), F.mat_lack((0.2, 0.2, 0.2), 0.5), avfasning=0.005)
    snoh = F.lada("hp_sno", (0.85, 0.06, 0.04), (0, -0.04, 3.39), sno, avfasning=0.01)
    tid = F.lada("hp_tidtabell", (0.3, 0.03, 0.42), (0, -0.05, 1.6), F.mat_papper((0.8, 0.78, 0.68)), avfasning=0.005)
    F.koppla([stolpe, sk1, sk2, snoh, tid], hp)
    hp.location = (gx0 - 0.6, 24.0, 0.15)
    hp.rotation_euler = (0, 0, 0.12)
    F.ljus_punkt("hp_skyltljus", (gx0 + 0.4, 22.6, 3.4), 20, (0.75, 0.85, 1.0), 0.2)
    sparvagn = spårvagn(F, "sparvagn", (-1.5, 38.0, 0))
    F.koppla([sparvagn], hp)
    F.yta(hp, "hallplats")
    # en väntande kvinna vid hållplatsen (silhuett)
    F.figur("vantande", (gx0 - 1.3, 25.2, 0.15), rot_z=math.pi * 0.9, hojd=1.66, rock=(0.18, 0.14, 0.11), kjol=True,
            hatt=False, scarf=(0.25, 0.2, 0.18), harlangd=0.5, har=(0.15, 0.1, 0.06), armar="fickor")

    # ---- den lilla bilen ----
    b = F.bil("bilen", (gx1 - 1.05, 25.5, 0), rot_z=math.pi / 2 + 0.02, farg=(0.42, 0.58, 0.66), langd=3.4)
    F.lada("bil_sno_tak", (1.45, 1.2, 0.07), (gx1 - 1.05, 25.65, 1.39), sno, avfasning=0.03)
    F.lada("bil_sno_motorhuv", (1.3, 0.9, 0.05), (gx1 - 1.05, 26.9, 0.95), sno, avfasning=0.02)
    F.yta(b, "bilen_ost")
    for o in F._med_barn(b):
        if o.name.startswith("bil_sno"):
            pass
    for o in bpy.data.objects:
        if o.name.startswith("bil_sno"):
            F.yta(o, "bilen_ost")

    # ---- gatlyktor med kallt ljus ----
    for i, (x, y) in enumerate([(gx0 - 0.5, 30.0), (gx1 + 0.5, 10.0), (gx1 + 0.5, 29.0)]):
        moderne_lykta(F, f"lykta{i}", (x, y, 0.15), 1 if x < 0 else -1, energi=700)

    F.ljus_punkt("bil_ljus", (gx1 - 2.5, 23.0, 3.5), 60, (0.75, 0.85, 1.0), 0.3)
    # ---- atmosfär: skymning ----
    F.varld((0.16, 0.19, 0.26), 0.55)
    F.ljus_sol("skymning", (-0.3, 0.9, -0.25), 0.25, (0.6, 0.68, 0.85), 15)
    F.dimma((40, 80, 20), (0, 38, 10), 0.03, (0.75, 0.8, 0.88), anisotropi=0.3)
    kam = (-3.5, -1.5, 1.62)
    snofall(F, kam, (-9, 9), (0.5, 30), (0, 10), antal=4000, storlek=0.013, seed=8)
    F.kamera(kam, (0.5, 20, 3.0), 24)
    F.exponering(0.6)
    return {}


def spårvagn(F, namn, plats):
    """En gammal spårvagn (Berlin), krämgul och röd, med tända lyktor."""
    g = F.grupp(namn)
    kram = F.mat_lack((0.72, 0.62, 0.38), 0.4)
    rod = F.mat_lack((0.42, 0.08, 0.05), 0.4)
    L, B = 11.0, 2.2
    d = [F.lada(namn + "_underrede", (B, L, 1.05), (0, 0, 0.75), rod, avfasning=0.06),
         F.lada(namn + "_overdel", (B, L, 1.2), (0, 0, 1.85), kram, avfasning=0.06),
         F.lada(namn + "_tak", (B - 0.1, L - 0.2, 0.3), (0, 0, 2.55), F.mat_lack((0.3, 0.3, 0.29), 0.5), avfasning=0.12),
         F.lada(namn + "_takdäck_sno", (B - 0.3, L - 0.6, 0.06), (0, 0, 2.72), F.mat_sno(), avfasning=0.03),
         F.lada(namn + "_frontglas", (1.8, 0.04, 0.85), (0, -L / 2 - 0.01, 1.95), F.mat_ljus((1.0, 0.8, 0.5), 1.2), avfasning=0.01)]
    for s in (-1, 1):
        for i in range(6):
            d.append(F.lada(namn + "_sidfonster", (0.04, 1.4, 0.75), (s * (B / 2 + 0.005), -L / 2 + 1.0 + i * 1.75, 1.95),
                            F.mat_ljus((1.0, 0.8, 0.5), 1.3), avfasning=0.01))
        d.append(F.cylinder(namn + "_lykta", 0.09, 0.05, (s * 0.65, -L / 2 - 0.03, 0.95), F.mat_ljus((1, 0.92, 0.75), 25), rot=(math.pi / 2, 0, 0)))
        d.append(F.ljus_spot(namn + "_stralk", (s * 0.65, -L / 2 - 0.2, 0.95), (s * 0.4, -L / 2 - 15, 0), 400, (1, 0.9, 0.7), 45, 0.6))
    d.append(F.lada(namn + "_linjeskylt", (1.0, 0.03, 0.24), (0, -L / 2 - 0.03, 2.5), F.mat_ljus((1.0, 0.92, 0.75), 2.0), avfasning=0.005))
    # strömavtagare
    d.append(F.lada(namn + "_bygel", (0.05, 0.05, 3.3), (0, 0.5, 4.2), F.mat_metall((0.2, 0.2, 0.2), 0.4), rot=(0.7, 0, 0)))
    d.append(F.lada(namn + "_bygel_topp", (1.0, 0.06, 0.04), (0, -0.6, 5.95), F.mat_metall((0.2, 0.2, 0.2), 0.4)))
    F.ljus_punkt(namn + "_inne", (plats[0], plats[1], 2.0), 80, (1, 0.8, 0.5), 0.5)
    F.koppla(d, g)
    g.location = plats
    return g


def moderne_lykta(F, namn, plats, sida=1, energi=600):
    """Gatlykta av östtyskt snitt: rak mast med en arm ut över gatan och en lykta med kallt (kvicksilver)ljus."""
    g = F.grupp(namn)
    m = F.mat_lack((0.2, 0.21, 0.2), 0.55)
    kall = (0.7, 0.85, 1.0)
    d = [F.cylinder(namn + "_mast", 0.09, 7.0, (0, 0, 3.5), m, radie2=0.06),
         F.lada(namn + "_arm", (1.6, 0.06, 0.06), (sida * 0.8, 0, 7.0), m),
         F.lada(namn + "_huv", (0.6, 0.32, 0.12), (sida * 1.55, 0, 6.95), m, avfasning=0.03),
         F.lada(namn + "_glas", (0.5, 0.26, 0.04), (sida * 1.55, 0, 6.87), F.mat_ljus(kall, 25), avfasning=0.01),
         F.lada(namn + "_huv_sno", (0.58, 0.3, 0.04), (sida * 1.55, 0, 7.03), F.mat_sno(), avfasning=0.015)]
    d.append(F.ljus_spot(namn + "_ljus", (sida * 1.55, 0, 6.82), (sida * 1.55, 0, 0), energi, kall, 110, 0.6, 0.15))
    F.koppla(d, g)
    g.location = plats
    return g


SCENER = {"checkpoint": _med_snabb(checkpoint), "ostberlin": _med_snabb(ostberlin)}
