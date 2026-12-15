"""Spelmotorns bibliotek för fotorealistiska bilder, renderade med Blender (Cycles).

Körs med en Python som har modulen bpy (pip install bpy), t.ex.
  <venv>/bin/python aventyr/orfeus/verktyg/rendera.py lagenhet
Se README för motorns fotoläge. En scen är en funktion som bygger upp en 3D-scen med
hjälpfunktionerna här och sätter en kamera. rendera() skapar sedan:

  bilder/<namn>.jpg           grundbilden (utan lager)
  bilder/<namn>__<lager>.png  ett utklipp per lager (t.ex. ett föremål som kan tas, en öppen dörr),
                              med mjuk alfakant, som motorn lägger ovanpå grundbilden
  bilder/bilddata.json        "foto": { namn: { fil, bredd, hojd, lager, yta } }

Klickytor: objekt markeras med yta(obj, "id") (id = föremålets id i äventyret, eller
"utgang:<riktning>"). Barnobjekt ärver förälderns yta. Kartan renderas med Workbench utan
ljus, där varje yta får en egen färg och allt annat är svart, så att det som skyms av
annat inte blir klickbart.

Lager: lager(objekt, "id", dolj=[...]) gör att objekten bara syns i lagret "id" (och att
objekten i dolj döljs i det lagret, t.ex. den stängda dörren när den öppna visas).
"""
import json
import math
import os
import random
import sys
import base64
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector, Euler

BREDD, HOJD = 1280, 800          # bildens storlek
KARTA_B, KARTA_H = 320, 200      # klickkartans storlek
UT = Path("bilder")              # sätts av äventyret
SNABB = "--snabb" in sys.argv    # lägre kvalitet för provrenderingar

_ytor = {}       # objektnamn -> ytnamn
_lager = {}      # lagernamn -> {"visa": [objektnamn], "dolj": [objektnamn]}
_kartdold = set()

rng = random.Random(1963)


# ---------------------------------------------------------------------------
#  Scen och rendering
# ---------------------------------------------------------------------------
def ny_scen():
    """Tömmer allt och ställer in Cycles."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _ytor.clear(); _lager.clear(); _kartdold.clear()
    rng.seed(1963)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 24 if SNABB else 160
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.volume_bounces = 1
    sc.cycles.volume_step_rate = 4.0 if SNABB else 2.0
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.cycles.seed = 7
    sc.render.resolution_x, sc.render.resolution_y = BREDD, HOJD
    sc.render.resolution_percentage = 50 if SNABB else 100
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        sc.view_settings.view_transform = "Filmic"
    w = bpy.data.worlds.new("Värld")
    sc.world = w
    varld((0.02, 0.022, 0.03), 1.0)
    return sc


def varld(farg=(0.02, 0.022, 0.03), styrka=1.0):
    """Himmel/omgivningsljus som en jämn färg."""
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (*farg, 1)
    bg.inputs[1].default_value = styrka


def exponering(ev):
    bpy.context.scene.view_settings.exposure = ev


def kamera(plats, sikte, brannvidd=35, skarpa=None, blandare=4.0):
    """Kamera i plats som tittar mot sikte. skarpa = avstånd för skärpedjup (None = allt skarpt)."""
    d = bpy.data.cameras.new("Kamera")
    d.lens = brannvidd
    d.sensor_width = 36
    d.clip_start, d.clip_end = 0.05, 500
    if skarpa:
        d.dof.use_dof = True
        d.dof.focus_distance = skarpa
        d.dof.aperture_fstop = blandare
    o = bpy.data.objects.new("Kamera", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = plats
    riktning = Vector(sikte) - Vector(plats)
    o.rotation_euler = riktning.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    return o


def yta(obj, namn):
    """Gör objektet (och dess barn) till klickytan namn."""
    for o in _med_barn(obj):
        _ytor[o.name] = namn
    return obj


def kartdold(obj):
    """Objektet syns inte i klickkartan (t.ex. glas och dimma, som annars skulle skymma)."""
    for o in _med_barn(obj):
        _kartdold.add(o.name)
    return obj


def lager(objekt, namn, dolj=()):
    """objekten syns bara i lagret namn. objekten i dolj döljs när lagret visas."""
    L = _lager.setdefault(namn, {"visa": [], "dolj": []})
    for obj in _lista(objekt):
        L["visa"] += [o.name for o in _med_barn(obj)]
    for obj in _lista(dolj):
        L["dolj"] += [o.name for o in _med_barn(obj)]
    return objekt


def _lista(x):
    return x if isinstance(x, (list, tuple)) else [x]


def _med_barn(obj):
    ut = [obj]
    for b in obj.children:
        ut += _med_barn(b)
    return ut


def _alla_lagerobjekt():
    s = set()
    for L in _lager.values():
        s.update(L["visa"])
    return s


def _satt_synlighet(visa_lager=None):
    """Grundläge: alla lagerobjekt dolda. Med visa_lager visas lagrets objekt och dess dolj-objekt döljs."""
    lagerobj = _alla_lagerobjekt()
    dolj = set(_lager[visa_lager]["dolj"]) if visa_lager else set()
    visa = set(_lager[visa_lager]["visa"]) if visa_lager else set()
    for o in bpy.data.objects:
        if o.get("verktyg"):
            o.hide_render = True
        elif o.name in visa:
            o.hide_render = False
        elif o.name in lagerobj or o.name in dolj:
            o.hide_render = True
        else:
            o.hide_render = False


def _render_till(fil, kant=None):
    sc = bpy.context.scene
    if kant:
        x0, y0, x1, y1 = kant   # pixlar, y nedifrån och upp
        sc.render.use_border = True
        sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x = x0 / BREDD, x1 / BREDD
        sc.render.border_min_y, sc.render.border_max_y = y0 / HOJD, y1 / HOJD
    else:
        sc.render.use_border = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.render.filepath = str(fil)
    bpy.ops.render.render(write_still=True)
    sc.render.use_border = False


def _projicerad_ruta(objektnamn, marginal=0.08):
    """Lagrets objekt projicerade på bilden: (x0, y0, x1, y1) i pixlar, y nedifrån."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    cam = sc.camera
    xs, ys = [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for n in objektnamn:
        o = bpy.data.objects[n]
        if o.type in ("LIGHT", "CAMERA", "EMPTY"):
            # ljus: ta med en ruta runt ljuskällan
            p = world_to_camera_view(sc, cam, o.matrix_world.translation)
            xs += [p.x - 0.1, p.x + 0.1]; ys += [p.y - 0.1, p.y + 0.1]
            continue
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            p = world_to_camera_view(sc, cam, oe.matrix_world @ Vector(c))
            if p.z > 0:
                xs.append(p.x); ys.append(p.y)
    if not xs:
        return None
    x0, x1 = min(xs) - marginal, max(xs) + marginal
    y0, y1 = min(ys) - marginal, max(ys) + marginal
    x0, x1 = max(0, x0), min(1, x1)
    y0, y1 = max(0, y0), min(1, y1)
    if x1 <= x0 or y1 <= y0:
        return None
    return (int(x0 * BREDD), int(y0 * HOJD), int(math.ceil(x1 * BREDD)), int(math.ceil(y1 * HOJD)))


def _efterbehandla(arr, x0=0, y0=0, gradering=None):
    """Färggradering och vinjett. arr är float 0..1 (h, w, 3) för ett utsnitt som börjar i (x0, y0) uppifrån."""
    g = gradering or {}
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w].astype(np.float32)
    nx = (xx / BREDD - 0.5) * 2
    ny = (yy / HOJD - 0.5) * 2
    r2 = nx * nx * 0.8 + ny * ny
    vin = 1 - g.get("vinjett", 0.32) * np.clip(r2 - 0.25, 0, None) ** 1.3
    arr = arr * vin[..., None]
    ton = np.array(g.get("ton", (0.97, 1.0, 1.04)), dtype=np.float32)   # kall ton
    arr = arr * ton
    # lyft svärtan lite (filmkänsla) och dämpa mättnaden
    lum = arr.mean(axis=2, keepdims=True)
    arr = lum + (arr - lum) * g.get("mattnad", 0.85)
    arr = g.get("svart", 0.012) + arr * (1 - g.get("svart", 0.012))
    return np.clip(arr, 0, 1)


def _las_png(fil):
    from PIL import Image
    return np.asarray(Image.open(fil).convert("RGB")).astype(np.float32) / 255.0


def _kodad_karta(k):
    """Run-length-kod (värde, antal ≤ 255) i base64, samma format som pixelbildernas klickytor."""
    buf = bytearray()
    flat = k.flatten()
    i = 0
    while i < len(flat):
        v = int(flat[i]); n = 1
        while i + n < len(flat) and flat[i + n] == v and n < 255:
            n += 1
        buf += bytes([v, n]); i += n
    return base64.b64encode(bytes(buf)).decode("ascii")


def _rendera_karta(tmp):
    """Klickkartan: Workbench, platta färger, en färg per yta."""
    sc = bpy.context.scene
    gammal = (sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage,
              sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure)
    cam = sc.camera.data
    dof = cam.dof.use_dof
    cam.dof.use_dof = False
    namn = sorted(set(_ytor.values()))
    farg = {}
    for i, n in enumerate(namn):
        farg[n] = (i + 1) / 255.0
    synlig = {}
    for o in bpy.data.objects:
        synlig[o.name] = o.hide_render
        if o.name in _kartdold or o.type == "LIGHT":
            o.hide_render = True
        if o.type == "MESH" or o.type == "CURVE" or o.type == "FONT":
            n = _ytor.get(o.name)
            v = farg[n] if n else 0.0
            o.color = (v, 0, 0, 1)
            # volymer (dimma) syns inte i Workbench men döljs för säkerhets skull
            if o.get("volym"):
                o.hide_render = True
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "FLAT"
    sc.display.shading.color_type = "OBJECT"
    sc.display.shading.show_shadows = False
    sc.display.shading.show_cavity = False
    sc.display.shading.show_object_outline = False
    sc.display.shading.show_specular_highlight = False
    sc.display.shading.show_xray = False
    sc.display.render_aa = "OFF"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0
    sc.render.resolution_x, sc.render.resolution_y = KARTA_B, KARTA_H
    sc.render.resolution_percentage = 100
    w = sc.world
    bg = w.node_tree.nodes.get("Background")
    gfarg = tuple(bg.inputs[0].default_value)
    sc.render.film_transparent = True
    _render_till(tmp)
    from PIL import Image
    im = np.asarray(Image.open(tmp).convert("RGBA")).astype(np.float32)
    # sRGB -> linjärt för att få tillbaka indexet
    r = im[..., 0] / 255.0
    lin = np.where(r <= 0.04045, r / 12.92, ((r + 0.055) / 1.055) ** 2.4)
    idx = np.rint(lin * 255).astype(np.int32)
    idx[im[..., 3] < 128] = 0
    idx[idx > len(namn)] = 0
    sc.render.film_transparent = False
    (sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage,
     sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure) = gammal
    cam.dof.use_dof = dof
    for o in bpy.data.objects:
        o.hide_render = synlig[o.name]
    bg.inputs[0].default_value = gfarg
    # Ta bort ytor som bara är några enstaka pixlar (brus i kanter)
    karta = idx.astype(np.uint8)
    return namn, karta


def rendera(namn, gradering=None, kvalitet=86):
    """Renderar grundbild, lager och klickkarta och skriver in scenen i bilddata.json."""
    from PIL import Image, ImageFilter
    UT.mkdir(parents=True, exist_ok=True)
    tmp = UT.parent / ".tmp_render" / namn
    tmp.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    skala = sc.render.resolution_percentage / 100

    # 1. Klickkartan (med alla lager i grundläge: lagerobjekt synliga, dolj-objekt synliga)
    for o in bpy.data.objects:
        o.hide_render = bool(o.get("verktyg"))
    # Objekt som bara finns i ett tillståndslager (har dolj) ska inte vara med i kartan
    tillstandsobj = set()
    for L in _lager.values():
        if L["dolj"]:
            tillstandsobj.update(L["visa"])
    for n in tillstandsobj:
        bpy.data.objects[n].hide_render = True
    ytnamn, karta = _rendera_karta(tmp / "karta.png")

    # 2. Grundbilden utan lagerobjekt
    _satt_synlighet(None)
    print(f"[foto] {namn}: grundbild", flush=True)
    _render_till(tmp / "bas.png")
    bas = _las_png(tmp / "bas.png")
    if skala != 1:
        bas_full = np.asarray(Image.fromarray((bas * 255).astype(np.uint8)).resize((BREDD, HOJD), Image.LANCZOS)).astype(np.float32) / 255
    else:
        bas_full = bas
    ut_bas = _efterbehandla(bas_full, 0, 0, gradering)
    Image.fromarray((ut_bas * 255).astype(np.uint8)).save(UT / f"{namn}.jpg", quality=kvalitet, optimize=True, progressive=True)

    # 3. Lagren: rendera bara rutan runt lagrets objekt
    lagerdata = []
    for lnamn, L in _lager.items():
        objn = L["visa"] + L["dolj"]
        ruta = _projicerad_ruta(objn)
        if not ruta:
            print(f"[foto] {namn}: lagret {lnamn} syns inte", flush=True)
            continue
        x0, y0, x1, y1 = ruta
        _satt_synlighet(lnamn)
        print(f"[foto] {namn}: lager {lnamn} {ruta}", flush=True)
        _render_till(tmp / "lager.png", (x0, y0, x1, y1))
        med = _las_png(tmp / "lager.png")
        if skala != 1:
            med = np.asarray(Image.fromarray((med * 255).astype(np.uint8)).resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(np.float32) / 255
        # rutan uppifrån räknat
        top = HOJD - y1
        h, w = med.shape[:2]
        h = min(h, HOJD - top); w = min(w, BREDD - x0)
        med = med[:h, :w]
        utan = bas_full[top:top + h, x0:x0 + w]
        diff = np.abs(med - utan).max(axis=2)
        mask = (diff > 0.025).astype(np.float32)
        mim = Image.fromarray((mask * 255).astype(np.uint8))
        mim = mim.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
        alfa = np.asarray(mim).astype(np.float32) / 255
        if alfa.max() < 0.05:
            print(f"[foto] {namn}: lagret {lnamn} ändrar ingenting", flush=True)
            continue
        # beskär till där alfa finns
        ys, xs = np.nonzero(alfa > 0.01)
        a0, a1, b0, b1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgb = _efterbehandla(med, x0, top, gradering)[a0:a1, b0:b1]
        rgba = np.dstack([rgb, alfa[a0:a1, b0:b1]])
        fil = f"{namn}__{lnamn}.png"
        Image.fromarray((rgba * 255).astype(np.uint8), "RGBA").save(UT / fil, optimize=True)
        lagerdata.append({"namn": lnamn, "fil": fil, "x": int(x0 + b0), "y": int(top + a0)})

    # 4. bilddata.json
    bd_fil = UT / "bilddata.json"
    try:
        bd = json.loads(bd_fil.read_text(encoding="utf-8")) if bd_fil.exists() else {}
    except ValueError:
        bd = {}
    bd.setdefault("foto", {})
    bd["foto"][namn] = {
        "fil": f"{namn}.jpg", "bredd": BREDD, "hojd": HOJD, "lager": lagerdata,
        "yta": {"bredd": KARTA_B, "hojd": KARTA_H, "namn": ytnamn, "karta": _kodad_karta(karta)},
    }
    ny = bd_fil.with_name(f".bilddata_{os.getpid()}.json")
    ny.write_text(json.dumps(bd, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(ny, bd_fil)
    # kontrollbild av klickytorna
    if "--karta" in sys.argv:
        pal = np.array([[0, 0, 0]] + [[rng.randint(60, 255) for _ in range(3)] for _ in ytnamn], dtype=np.uint8)
        Image.fromarray(pal[karta]).resize((BREDD // 2, HOJD // 2), Image.NEAREST).save(tmp / f"{namn}_karta.png")
    print(f"[foto] {namn}: klar ({len(lagerdata)} lager, ytor: {', '.join(ytnamn)})", flush=True)


# ---------------------------------------------------------------------------
#  Material (procedurella)
# ---------------------------------------------------------------------------
def _mat(namn):
    m = bpy.data.materials.new(namn)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    return m, nt, p


def _in(p, *namn):
    for n in namn:
        if n in p.inputs:
            return p.inputs[n]
    raise KeyError(namn)


def _koord(nt, skala=1.0, objekt=True):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (skala, skala, skala)
    nt.links.new(tc.outputs["Object" if objekt else "Generated"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def _brus(nt, vek, skala=5, detalj=6, grovhet=0.55):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = skala
    n.inputs["Detail"].default_value = detalj
    n.inputs["Roughness"].default_value = grovhet
    nt.links.new(vek, n.inputs["Vector"])
    return n


def _ramp(nt, inp, farger):
    r = nt.nodes.new("ShaderNodeValToRGB")
    els = r.color_ramp.elements
    els[0].position, els[0].color = farger[0][0], (*farger[0][1], 1)
    els[1].position, els[1].color = farger[-1][0], (*farger[-1][1], 1)
    for pos, c in farger[1:-1]:
        e = els.new(pos); e.color = (*c, 1)
    nt.links.new(inp, r.inputs["Fac"])
    return r


def _bump(nt, p, hojd, styrka=0.2, avstand=0.02):
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = styrka
    b.inputs["Distance"].default_value = avstand
    nt.links.new(hojd, b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    return b


def _morka(c, k):
    return tuple(x * k for x in c)


def mat_enkel(farg, grovhet=0.5, metall=0.0, namn="enkel"):
    m, nt, p = _mat(namn)
    p.inputs["Base Color"].default_value = (*farg, 1)
    p.inputs["Roughness"].default_value = grovhet
    p.inputs["Metallic"].default_value = metall
    return m


def mat_puts(farg=(0.55, 0.52, 0.46), smuts=0.25, skala=3.0, grovhet=0.85):
    """Målad puts/vägg med fläckar och lätt struktur."""
    m, nt, p = _mat("puts")
    v = _koord(nt, skala)
    n = _brus(nt, v, 2.0, 8, 0.6)
    r = _ramp(nt, n.outputs["Fac"], [(0.3, _morka(farg, 1 - smuts)), (0.7, farg)])
    nt.links.new(r.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = grovhet
    fin = _brus(nt, v, 60, 4, 0.7)
    _bump(nt, p, fin.outputs["Fac"], 0.08)
    return m


def mat_tapet(farg1=(0.32, 0.30, 0.22), farg2=(0.26, 0.24, 0.17), randbredd=8.0, smuts=0.3):
    """Randig tapet, blekt och lite fläckig."""
    m, nt, p = _mat("tapet")
    v = _koord(nt, 1.0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(v, sep.inputs[0])
    vag = nt.nodes.new("ShaderNodeTexWave")
    vag.wave_type = "BANDS"; vag.bands_direction = "X"
    vag.inputs["Scale"].default_value = randbredd
    vag.inputs["Distortion"].default_value = 0.0
    nt.links.new(v, vag.inputs["Vector"])
    # använd både X och Y-band så att väggar i båda riktningarna får ränder
    vag2 = nt.nodes.new("ShaderNodeTexWave")
    vag2.wave_type = "BANDS"; vag2.bands_direction = "Y"
    vag2.inputs["Scale"].default_value = randbredd
    nt.links.new(v, vag2.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    nt.links.new(vag.outputs["Fac"], mx.inputs[0]); nt.links.new(vag2.outputs["Fac"], mx.inputs[1])
    r = _ramp(nt, mx.outputs[0], [(0.45, farg2), (0.55, farg1)])
    n = _brus(nt, v, 1.5, 6)
    smutsramp = _ramp(nt, n.outputs["Fac"], [(0.35, (1 - smuts,) * 3), (0.7, (1, 1, 1))])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(r.outputs["Color"], mul.inputs[6]); nt.links.new(smutsramp.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.8
    return m


def mat_tra(farg=(0.25, 0.13, 0.06), skala=2.0, grovhet=0.4, ringar=True):
    """Trä med ådring (vågtextur + brus). Lackat när grovhet är låg."""
    m, nt, p = _mat("trä")
    v = _koord(nt, 1.0)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (skala * 0.4, skala * 0.4, skala * 6)
    nt.links.new(v, mp.inputs["Vector"])
    vag = nt.nodes.new("ShaderNodeTexWave")
    vag.wave_type = "RINGS" if ringar else "BANDS"
    vag.inputs["Scale"].default_value = 3.0
    vag.inputs["Distortion"].default_value = 8.0
    vag.inputs["Detail"].default_value = 3.0
    nt.links.new(mp.outputs[0], vag.inputs["Vector"])
    r = _ramp(nt, vag.outputs["Fac"], [(0.0, _morka(farg, 0.55)), (0.6, farg), (1.0, _morka(farg, 1.25))])
    nt.links.new(r.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = grovhet
    _bump(nt, p, vag.outputs["Fac"], 0.03)
    return m


def mat_golvplank(farg=(0.22, 0.12, 0.06), plankbredd=0.14, grovhet=0.35):
    """Plankgolv: plankor längs X, varierande ton per planka, ådring."""
    m, nt, p = _mat("golv")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    # planknummer = floor(y / bredd)
    div = nt.nodes.new("ShaderNodeMath"); div.operation = "DIVIDE"
    div.inputs[1].default_value = plankbredd
    nt.links.new(sep.outputs["Y"], div.inputs[0])
    fl = nt.nodes.new("ShaderNodeMath"); fl.operation = "FLOOR"
    nt.links.new(div.outputs[0], fl.inputs[0])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "1D"
    nt.links.new(fl.outputs[0], wn.inputs["W"])
    # skarvar: fract(y/bredd) nära 0
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
    nt.links.new(div.outputs[0], fr.inputs[0])
    skarv = _ramp(nt, fr.outputs[0], [(0.0, (0.2, 0.2, 0.2)), (0.04, (1, 1, 1)), (0.96, (1, 1, 1)), (1.0, (0.3, 0.3, 0.3))])
    # ådring
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.6, 12, 12)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeVectorMath"); add.operation = "ADD"
    nt.links.new(mp.outputs[0], add.inputs[0])
    nt.links.new(wn.outputs["Value"], add.inputs[1])
    vag = nt.nodes.new("ShaderNodeTexWave"); vag.wave_type = "BANDS"; vag.bands_direction = "X"
    vag.inputs["Scale"].default_value = 0.5; vag.inputs["Distortion"].default_value = 6; vag.inputs["Detail"].default_value = 4
    nt.links.new(add.outputs[0], vag.inputs["Vector"])
    ton = _ramp(nt, wn.outputs["Value"], [(0.0, _morka(farg, 0.75)), (1.0, _morka(farg, 1.25))])
    adr = _ramp(nt, vag.outputs["Fac"], [(0.0, (0.7, 0.7, 0.7)), (1.0, (1.05, 1.05, 1.05))])
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.blend_type = "MULTIPLY"; m1.inputs["Factor"].default_value = 1
    nt.links.new(ton.outputs["Color"], m1.inputs[6]); nt.links.new(adr.outputs["Color"], m1.inputs[7])
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs["Factor"].default_value = 1
    nt.links.new(m1.outputs[2], m2.inputs[6]); nt.links.new(skarv.outputs["Color"], m2.inputs[7])
    nt.links.new(m2.outputs[2], p.inputs["Base Color"])
    # nött lack: grovheten varierar
    n = _brus(nt, _koord(nt, 1.0), 3, 5)
    gr = _ramp(nt, n.outputs["Fac"], [(0.3, (grovhet * 0.6,) * 3), (0.7, (grovhet * 1.6,) * 3)])
    nt.links.new(gr.outputs["Color"], p.inputs["Roughness"])
    _bump(nt, p, skarv.outputs["Color"], 0.15, 0.005)
    return m


def mat_tegel(farg=(0.36, 0.17, 0.10), fog=(0.45, 0.43, 0.40), skala=1.0, sot=0.4, vat=0.0):
    """Tegelvägg (London: brun-gul eller rödbrun, sotig)."""
    m, nt, p = _mat("tegel")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (skala, skala, skala)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    # Tegeltexturen arbetar i XY; rotera så att den ligger i väggens plan (XZ och YZ)
    sw = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(mp.outputs[0], sw.inputs[0])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    nt.links.new(sw.outputs["X"], add.inputs[0]); nt.links.new(sw.outputs["Y"], add.inputs[1])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add.outputs[0], cmb.inputs["X"]); nt.links.new(sw.outputs["Z"], cmb.inputs["Y"])
    b = nt.nodes.new("ShaderNodeTexBrick")
    b.inputs["Scale"].default_value = 1.0
    b.inputs["Mortar Size"].default_value = 0.012
    b.inputs["Brick Width"].default_value = 0.215
    b.inputs["Row Height"].default_value = 0.075
    b.inputs["Bias"].default_value = 0.0
    b.inputs["Color1"].default_value = (*farg, 1)
    b.inputs["Color2"].default_value = (*_morka(farg, 0.7), 1)
    b.inputs["Mortar"].default_value = (*fog, 1)
    nt.links.new(cmb.outputs[0], b.inputs["Vector"])
    n = _brus(nt, mp.outputs[0], 1.2, 8)
    sotr = _ramp(nt, n.outputs["Fac"], [(0.3, (1 - sot,) * 3), (0.75, (1, 1, 1))])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1
    nt.links.new(b.outputs["Color"], mul.inputs[6]); nt.links.new(sotr.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.9 - vat * 0.6
    fin = _brus(nt, mp.outputs[0], 40, 4)
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1
    nt.links.new(b.outputs["Fac"], inv.inputs[1])
    h = nt.nodes.new("ShaderNodeMath"); h.operation = "ADD"
    sk = nt.nodes.new("ShaderNodeMath"); sk.operation = "MULTIPLY"; sk.inputs[1].default_value = 0.3
    nt.links.new(fin.outputs["Fac"], sk.inputs[0])
    nt.links.new(inv.outputs[0], h.inputs[0]); nt.links.new(sk.outputs[0], h.inputs[1])
    _bump(nt, p, h.outputs[0], 0.5, 0.01)
    return m


def mat_sten(farg=(0.42, 0.41, 0.39), skala=2.0, grovhet=0.8, flackar=0.3):
    """Sten/betong/portlandsten."""
    m, nt, p = _mat("sten")
    v = _koord(nt, skala)
    n = _brus(nt, v, 3, 10, 0.65)
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 8
    nt.links.new(v, vo.inputs["Vector"])
    r = _ramp(nt, n.outputs["Fac"], [(0.25, _morka(farg, 1 - flackar)), (0.75, _morka(farg, 1.1))])
    nt.links.new(r.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = grovhet
    _bump(nt, p, n.outputs["Fac"], 0.25)
    return m


def mat_gata(farg=(0.07, 0.07, 0.075), vat=0.6, kullersten=False, sno=0.0):
    """Gata: asfalt eller kullersten, våt med pölar (vat 0..1) och ev. snöfläckar."""
    m, nt, p = _mat("gata")
    v = _koord(nt, 1.0)
    n = _brus(nt, v, 0.6, 6, 0.6)
    pol = _ramp(nt, n.outputs["Fac"], [(0.45, (0.55,) * 3), (0.55, (0.05,) * 3)])
    if kullersten:
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"
        vo.inputs["Scale"].default_value = 9
        nt.links.new(v, vo.inputs["Vector"])
        kant = _ramp(nt, vo.outputs["Distance"], [(0.0, (0, 0, 0)), (0.08, (1, 1, 1))])
        _bump(nt, p, kant.outputs["Color"], 0.6, 0.02)
        stenton = nt.nodes.new("ShaderNodeTexVoronoi"); stenton.inputs["Scale"].default_value = 9
        nt.links.new(v, stenton.inputs["Vector"])
        r = _ramp(nt, stenton.outputs["Color"], [(0.0, _morka(farg, 0.7)), (1.0, _morka(farg, 1.6))])
        bas = r.outputs["Color"]
    else:
        fin = _brus(nt, v, 80, 3)
        _bump(nt, p, fin.outputs["Fac"], 0.15)
        r = _ramp(nt, fin.outputs["Fac"], [(0.3, _morka(farg, 0.8)), (0.7, _morka(farg, 1.2))])
        bas = r.outputs["Color"]
    gr = nt.nodes.new("ShaderNodeMath"); gr.operation = "MULTIPLY_ADD"
    nt.links.new(pol.outputs["Color"], gr.inputs[0])
    gr.inputs[1].default_value = 1.0
    gr.inputs[2].default_value = 0.35 * (1 - vat)
    if sno > 0:
        sn = _brus(nt, v, 0.9, 8, 0.7)
        snr = _ramp(nt, sn.outputs["Fac"], [(0.62 - sno * 0.3, (0, 0, 0)), (0.66 - sno * 0.3, (1, 1, 1))])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        nt.links.new(snr.outputs["Color"], mix.inputs["Factor"])
        nt.links.new(bas, mix.inputs[6]); mix.inputs[7].default_value = (0.75, 0.77, 0.8, 1)
        nt.links.new(mix.outputs[2], p.inputs["Base Color"])
        mr = nt.nodes.new("ShaderNodeMath"); mr.operation = "MAXIMUM"
        nt.links.new(gr.outputs[0], mr.inputs[0])
        sm = nt.nodes.new("ShaderNodeMath"); sm.operation = "MULTIPLY"; sm.inputs[1].default_value = 0.85
        nt.links.new(snr.outputs["Color"], sm.inputs[0])
        nt.links.new(sm.outputs[0], mr.inputs[1])
        nt.links.new(mr.outputs[0], p.inputs["Roughness"])
    else:
        nt.links.new(bas, p.inputs["Base Color"])
        nt.links.new(gr.outputs[0], p.inputs["Roughness"])
    return m


def mat_sno(farg=(0.8, 0.82, 0.86)):
    m, nt, p = _mat("snö")
    p.inputs["Base Color"].default_value = (*farg, 1)
    p.inputs["Roughness"].default_value = 0.65
    _in(p, "Subsurface Weight", "Subsurface").default_value = 0.2
    v = _koord(nt, 1.0)
    n = _brus(nt, v, 4, 8)
    _bump(nt, p, n.outputs["Fac"], 0.35, 0.05)
    return m


def mat_metall(farg=(0.6, 0.6, 0.62), grovhet=0.35, rost=0.0):
    m, nt, p = _mat("metall")
    p.inputs["Metallic"].default_value = 1.0
    v = _koord(nt, 2.0)
    n = _brus(nt, v, 6, 6)
    gr = _ramp(nt, n.outputs["Fac"], [(0.3, (grovhet * 0.7,) * 3), (0.7, (grovhet * 1.4,) * 3)])
    nt.links.new(gr.outputs["Color"], p.inputs["Roughness"])
    if rost:
        rr = _ramp(nt, n.outputs["Fac"], [(0.6 - rost * 0.3, farg), (0.7, (0.25, 0.1, 0.04))])
        nt.links.new(rr.outputs["Color"], p.inputs["Base Color"])
    else:
        p.inputs["Base Color"].default_value = (*farg, 1)
    return m


def mat_lack(farg=(0.02, 0.02, 0.02), grovhet=0.25):
    """Lackad/emaljerad yta (bilar, telefonkiosk, lyktstolpar, dörrar)."""
    m, nt, p = _mat("lack")
    p.inputs["Base Color"].default_value = (*farg, 1)
    p.inputs["Roughness"].default_value = grovhet
    _in(p, "Coat Weight", "Clearcoat").default_value = 0.6
    return m


def mat_glas(farg=(0.9, 0.95, 0.95), grovhet=0.02, smuts=0.0):
    m, nt, p = _mat("glas")
    p.inputs["Base Color"].default_value = (*farg, 1)
    p.inputs["Roughness"].default_value = grovhet
    _in(p, "Transmission Weight", "Transmission").default_value = 1.0
    p.inputs["IOR"].default_value = 1.45
    if smuts:
        v = _koord(nt, 3.0)
        n = _brus(nt, v, 5, 8)
        gr = _ramp(nt, n.outputs["Fac"], [(0.4, (grovhet,) * 3), (0.8, (grovhet + smuts,) * 3)])
        nt.links.new(gr.outputs["Color"], p.inputs["Roughness"])
    return m


def mat_tyg(farg=(0.15, 0.15, 0.16), glans=0.15, skala=200):
    """Ylle/tyg (rockar, möbeltyg, gardiner)."""
    m, nt, p = _mat("tyg")
    v = _koord(nt, 1.0)
    n = _brus(nt, v, skala, 3)
    r = _ramp(nt, n.outputs["Fac"], [(0.3, _morka(farg, 0.85)), (0.7, _morka(farg, 1.1))])
    nt.links.new(r.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.9
    _in(p, "Sheen Weight", "Sheen").default_value = glans
    try:
        p.inputs["Sheen Tint"].default_value = (*_morka(farg, 2.0), 1)
    except (KeyError, TypeError):
        pass
    _bump(nt, p, n.outputs["Fac"], 0.1, 0.002)
    return m


def mat_lader(farg=(0.12, 0.05, 0.025), grovhet=0.45):
    m, nt, p = _mat("läder")
    v = _koord(nt, 1.0)
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 120
    nt.links.new(v, vo.inputs["Vector"])
    n = _brus(nt, v, 4, 6)
    r = _ramp(nt, n.outputs["Fac"], [(0.3, _morka(farg, 0.7)), (0.7, _morka(farg, 1.3))])
    nt.links.new(r.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = grovhet
    _bump(nt, p, vo.outputs["Distance"], 0.1, 0.002)
    return m


def mat_papper(farg=(0.78, 0.74, 0.62), grovhet=0.8):
    m, nt, p = _mat("papper")
    v = _koord(nt, 1.0)
    n = _brus(nt, v, 8, 6)
    r = _ramp(nt, n.outputs["Fac"], [(0.3, _morka(farg, 0.9)), (0.7, farg)])
    nt.links.new(r.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = grovhet
    return m


def mat_hud(farg=(0.62, 0.42, 0.32)):
    m, nt, p = _mat("hud")
    p.inputs["Base Color"].default_value = (*farg, 1)
    p.inputs["Roughness"].default_value = 0.55
    _in(p, "Subsurface Weight", "Subsurface").default_value = 0.25
    try:
        p.inputs["Subsurface Radius"].default_value = (0.9, 0.35, 0.2)
        _in(p, "Subsurface Scale").default_value = 0.01
    except KeyError:
        pass
    return m


def mat_ljus(farg=(1.0, 0.8, 0.55), styrka=8.0):
    """Självlysande yta (glödlampa, fönster med ljus bakom, neon)."""
    m = bpy.data.materials.new("ljus")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*farg, 1)
    e.inputs["Strength"].default_value = styrka
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    return m


def mat_bild(fil, grovhet=0.6):
    """Material med en bild (t.ex. en affisch som ritats med PIL)."""
    m, nt, p = _mat("bild")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(fil))
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = grovhet
    return m


# ---------------------------------------------------------------------------
#  Geometri
# ---------------------------------------------------------------------------
def _lank(o, forälder=None):
    bpy.context.scene.collection.objects.link(o)
    if forälder:
        o.parent = forälder
    return o


def _avfasa(o, bredd, segment=2):
    if bredd and bredd > 0:
        b = o.modifiers.new("avfasning", "BEVEL")
        b.width = bredd
        b.segments = segment
        b.limit_method = "ANGLE"
    return o


def _jamn(o):
    if o.type == "MESH":
        for pol in o.data.polygons:
            pol.use_smooth = True
    return o


def lada(namn, storlek, plats, mat=None, rot=(0, 0, 0), avfasning=0.005, forälder=None):
    """Rätblock med storlek (x, y, z) och mittpunkt i plats."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=plats, rotation=rot)
    o = bpy.context.object
    o.name = namn
    o.scale = storlek
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _avfasa(o, avfasning)
    if mat:
        o.data.materials.append(mat)
    if forälder:
        o.parent = forälder
        o.matrix_parent_inverse = forälder.matrix_world.inverted()
    return o


def cylinder(namn, radie, hojd, plats, mat=None, rot=(0, 0, 0), sidor=32, avfasning=0.0, radie2=None, forälder=None):
    if radie2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=radie, depth=hojd, location=plats, rotation=rot, vertices=sidor)
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=radie, radius2=radie2, depth=hojd, location=plats, rotation=rot, vertices=sidor)
    o = bpy.context.object
    o.name = namn
    _jamn(o)
    _avfasa(o, avfasning)
    if mat:
        o.data.materials.append(mat)
    if forälder:
        o.parent = forälder
        o.matrix_parent_inverse = forälder.matrix_world.inverted()
    return o


def klot(namn, radie, plats, mat=None, skala=(1, 1, 1), forälder=None, delning=3):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=radie, location=plats, subdivisions=delning)
    o = bpy.context.object
    o.name = namn
    o.scale = skala
    _jamn(o)
    if mat:
        o.data.materials.append(mat)
    if forälder:
        o.parent = forälder
        o.matrix_parent_inverse = forälder.matrix_world.inverted()
    return o


def plan(namn, storlek, plats, mat=None, rot=(0, 0, 0)):
    """Plan med storlek (x, y), med UV för bildmaterial."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=plats, rotation=rot)
    o = bpy.context.object
    o.name = namn
    o.scale = (storlek[0], storlek[1], 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        o.data.materials.append(mat)
    return o


def text(namn, s, plats, storlek=0.2, mat=None, rot=(math.pi / 2, 0, 0), djup=0.003, justering="CENTER", typsnitt=None):
    """3D-text (skyltar). Står upprätt mot -Y som standard."""
    c = bpy.data.curves.new(namn, "FONT")
    c.body = s
    c.size = storlek
    c.extrude = djup
    c.align_x = justering
    c.align_y = "CENTER"
    if typsnitt:
        c.font = bpy.data.fonts.load(typsnitt)
    o = bpy.data.objects.new(namn, c)
    _lank(o)
    o.location = plats
    o.rotation_euler = rot
    if mat:
        c.materials.append(mat)
    return o


def grupp(namn, plats=(0, 0, 0), rot=(0, 0, 0)):
    """Tomt objekt som förälder för en grupp (flytta/rotera allt på en gång, ge allt samma yta)."""
    o = bpy.data.objects.new(namn, None)
    _lank(o)
    o.location = plats
    o.rotation_euler = rot
    return o


def koppla(barn, foralder):
    """Gör barn till barn av foralder utan att flytta dem."""
    bpy.context.view_layer.update()
    for b in _lista(barn):
        mw = b.matrix_world.copy()
        b.parent = foralder
        b.matrix_world = mw
    return foralder


def subtrahera(o, verktyg):
    """Boolesk skillnad: hål i o där verktyg finns (verktyget göms)."""
    m = o.modifiers.new("hål", "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.object = verktyg
    m.solver = "EXACT"
    verktyg.hide_render = True
    verktyg.hide_viewport = True
    verktyg["verktyg"] = True
    _kartdold.add(verktyg.name)
    return o


# ---------------------------------------------------------------------------
#  Ljus och atmosfär
# ---------------------------------------------------------------------------
def ljus_yta(namn, plats, sikte, storlek=(1, 1), energi=200, farg=(1, 0.9, 0.8), spridning=None):
    d = bpy.data.lights.new(namn, "AREA")
    d.shape = "RECTANGLE"
    d.size, d.size_y = storlek
    d.energy = energi
    d.color = farg
    if spridning is not None:
        d.spread = spridning
    o = bpy.data.objects.new(namn, d)
    _lank(o)
    o.location = plats
    o.rotation_euler = (Vector(sikte) - Vector(plats)).to_track_quat("-Z", "Y").to_euler()
    return o


def ljus_punkt(namn, plats, energi=60, farg=(1, 0.75, 0.45), radie=0.05):
    d = bpy.data.lights.new(namn, "POINT")
    d.energy = energi
    d.color = farg
    d.shadow_soft_size = radie
    o = bpy.data.objects.new(namn, d)
    _lank(o)
    o.location = plats
    return o


def ljus_spot(namn, plats, sikte, energi=500, farg=(1, 0.85, 0.6), vinkel=40, mjukhet=0.4, radie=0.05):
    d = bpy.data.lights.new(namn, "SPOT")
    d.energy = energi
    d.color = farg
    d.spot_size = math.radians(vinkel)
    d.spot_blend = mjukhet
    d.shadow_soft_size = radie
    o = bpy.data.objects.new(namn, d)
    _lank(o)
    o.location = plats
    o.rotation_euler = (Vector(sikte) - Vector(plats)).to_track_quat("-Z", "Y").to_euler()
    return o


def ljus_sol(namn, riktning=(0.5, 0.3, -1), energi=2.0, farg=(0.8, 0.85, 1.0), vinkel=3.0):
    d = bpy.data.lights.new(namn, "SUN")
    d.energy = energi
    d.color = farg
    d.angle = math.radians(vinkel)
    o = bpy.data.objects.new(namn, d)
    _lank(o)
    o.rotation_euler = Vector(riktning).to_track_quat("-Z", "Y").to_euler()
    return o


def dimma(storlek=(40, 40, 15), plats=(0, 0, 5), tathet=0.02, farg=(0.8, 0.82, 0.85), anisotropi=0.3, brus=0.0):
    """En låda med volymspridning (dimma, rök, dis). Ljuskäglor syns i den."""
    o = lada("dimma", storlek, plats, avfasning=0)
    m = bpy.data.materials.new("dimma")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (*farg, 1)
    v.inputs["Anisotropy"].default_value = anisotropi
    if brus:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.25; n.inputs["Detail"].default_value = 3
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        r = nt.nodes.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value = 0.35; r.inputs["From Max"].default_value = 0.75
        r.inputs["To Min"].default_value = tathet * (1 - brus); r.inputs["To Max"].default_value = tathet * (1 + brus)
        nt.links.new(n.outputs["Fac"], r.inputs["Value"])
        nt.links.new(r.outputs["Result"], v.inputs["Density"])
    else:
        v.inputs["Density"].default_value = tathet
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    o.data.materials.append(m)
    o["volym"] = True
    if hasattr(o, "visible_shadow"):
        o.visible_shadow = False
    _kartdold.add(o.name)
    return o


# ---------------------------------------------------------------------------
#  Byggdelar: rum, fönster, dörrar, möbler
# ---------------------------------------------------------------------------
def rum(bredd, djup, hojd, golv, vagg, tak=None, lister=True, listmat=None, utan=()):
    """Ett rum: golv i z=0 mellan x=±bredd/2 och y=0..djup. Väggarna heter vagg_bak (y=djup),
    vagg_v (x=-bredd/2), vagg_h (x=+bredd/2) och vagg_fram (y=0, utelämnas oftast: kameran står där).
    utan = väggar som inte ska byggas, t.ex. ("fram",). Returnerar dict med objekten."""
    t = 0.12
    ut = {}
    ut["golv"] = lada("golv", (bredd + 2 * t, djup + 2 * t, t), (0, djup / 2, -t / 2), golv, avfasning=0)
    if tak is not False:
        ut["tak"] = lada("tak", (bredd + 2 * t, djup + 2 * t, t), (0, djup / 2, hojd + t / 2), tak or mat_puts((0.7, 0.68, 0.62), 0.15), avfasning=0)
    delar = {"bak": ((bredd + 2 * t, t, hojd), (0, djup + t / 2, hojd / 2)),
             "v": ((t, djup + 2 * t, hojd), (-bredd / 2 - t / 2, djup / 2, hojd / 2)),
             "h": ((t, djup + 2 * t, hojd), (bredd / 2 + t / 2, djup / 2, hojd / 2)),
             "fram": ((bredd + 2 * t, t, hojd), (0, -t / 2, hojd / 2))}
    for k, (s, p) in delar.items():
        if k in utan:
            continue
        ut["vagg_" + k] = lada("vagg_" + k, s, p, vagg, avfasning=0)
    if lister:
        lm = listmat or mat_lack((0.55, 0.52, 0.45), 0.4)
        lh = 0.14
        for k, (s, p) in delar.items():
            if k in utan:
                continue
            if k in ("bak", "fram"):
                y = djup - 0.012 if k == "bak" else 0.012
                ut["list_" + k] = lada("list_" + k, (bredd, 0.025, lh), (0, y, lh / 2), lm, avfasning=0.004)
            else:
                x = -bredd / 2 + 0.012 if k == "v" else bredd / 2 - 0.012
                ut["list_" + k] = lada("list_" + k, (0.025, djup, lh), (x, djup / 2, lh / 2), lm, avfasning=0.004)
    return ut


def hal(vagg, plats, storlek):
    """Gör ett hål (för fönster eller dörr) i en vägg. storlek = (x, y, z) för hålets låda."""
    v = lada("hål", storlek, plats, avfasning=0)
    subtrahera(vagg, v)
    return v


def fonster(namn, plats, bredd=1.0, hojd=1.6, rot_z=0.0, ram=None, glas=None, sprojs=(2, 3), djup=0.12):
    """Ett spröjsat fönster (engelskt skjutfönster) som står i XZ-planet, centrerat i plats.
    rot_z vrider det (pi/2 för en vägg längs Y). Returnerar förälderobjektet."""
    ram = ram or mat_lack((0.75, 0.73, 0.68), 0.45)
    glas = glas or mat_glas(smuts=0.15)
    t = 0.05
    delar = [lada(namn + "_ram_v", (t, djup, hojd), (-bredd / 2 + t / 2, 0, 0), ram),
             lada(namn + "_ram_h", (t, djup, hojd), (bredd / 2 - t / 2, 0, 0), ram),
             lada(namn + "_ram_o", (bredd, djup, t), (0, 0, hojd / 2 - t / 2), ram),
             lada(namn + "_bleck", (bredd + 0.1, djup + 0.08, t * 1.2), (0, -0.03, -hojd / 2 + t / 2), ram),
             lada(namn + "_mitt", (bredd, djup * 0.6, t * 0.9), (0, 0, 0), ram)]
    nx, nz = sprojs
    for i in range(1, nx):
        x = -bredd / 2 + bredd * i / nx
        delar.append(lada(namn + f"_sx{i}", (0.018, 0.03, hojd), (x, 0, 0), ram, avfasning=0.003))
    for j in range(1, nz * 2):
        if j == nz:
            continue
        z = -hojd / 2 + hojd * j / (nz * 2)
        delar.append(lada(namn + f"_sz{j}", (bredd, 0.03, 0.018), (0, 0, z), ram, avfasning=0.003))
    gl = lada(namn + "_glas", (bredd - 2 * t, 0.006, hojd - 2 * t), (0, 0, 0), glas, avfasning=0)
    _kartdold.add(gl.name)
    delar.append(gl)
    g = grupp(namn)
    koppla(delar, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def dorr(namn, plats, bredd=0.9, hojd=2.05, rot_z=0.0, mat=None, handtag=None, oppen_vinkel=0.0, karm=None):
    """Spegeldörr med karm, står i XZ-planet med underkantens mitt i plats. Gångjärnen sitter till vänster
    (sett från -Y). oppen_vinkel öppnar den (radianer, positivt = inåt mot +Y).
    Returnerar (dörren, bladet): bladet kan göras till lager eller klickyta för sig."""
    mat = mat or mat_lack((0.12, 0.1, 0.09), 0.35)
    karm = karm or mat
    handtag = handtag or mat_metall((0.75, 0.6, 0.35), 0.25)
    blad = [lada(namn + "_dorrblad", (bredd, 0.045, hojd), (0, 0, hojd / 2), mat, avfasning=0.006)]
    for (zz, zw, zh) in [(0.72, 0.62, 0.5), (0.28, 0.62, 0.36)]:
        blad.append(lada(namn + "_spegel", (bredd * zw, 0.06, hojd * zh), (0, 0, hojd * zz), mat, avfasning=0.012))
    blad.append(klot(namn + "_handtag", 0.03, (bredd / 2 - 0.08, -0.05, hojd * 0.47), handtag))
    blad.append(klot(namn + "_handtag2", 0.03, (bredd / 2 - 0.08, 0.05, hojd * 0.47), handtag))
    piv = grupp(namn + "_blad", (-bredd / 2, 0, 0))
    koppla(blad, piv)
    k = 0.07
    karmdelar = [lada(namn + "_karm_v", (k, 0.16, hojd + k), (-bredd / 2 - k / 2, 0, (hojd + k) / 2), karm),
                 lada(namn + "_karm_h", (k, 0.16, hojd + k), (bredd / 2 + k / 2, 0, (hojd + k) / 2), karm),
                 lada(namn + "_karm_o", (bredd + 2 * k, 0.16, k), (0, 0, hojd + k / 2), karm)]
    g = grupp(namn)
    koppla(karmdelar + [piv], g)
    piv.rotation_euler = (0, 0, oppen_vinkel)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g, piv


def bok(namn, plats, storlek=(0.03, 0.18, 0.24), farg=None, lutning=0.0, forälder=None):
    farg = farg or rng.choice([(0.25, 0.05, 0.04), (0.06, 0.12, 0.08), (0.05, 0.06, 0.15), (0.35, 0.28, 0.16),
                               (0.12, 0.08, 0.05), (0.4, 0.33, 0.22), (0.1, 0.1, 0.1), (0.3, 0.15, 0.05)])
    m = mat_lader(farg, 0.5) if rng.random() < 0.5 else mat_tyg(farg, 0.2, 300)
    o = lada(namn, storlek, plats, m, rot=(lutning, 0, 0), avfasning=0.003)
    if forälder:
        o.parent = forälder
    return o


def bokhylla(namn, plats, bredd=1.2, hojd=2.0, djup=0.3, hyllor=5, rot_z=0.0, tra=None, fyllnad=0.85):
    """Bokhylla full av böcker. Står med baksidan mot +Y (framsidan mot -Y) innan rot_z."""
    g = grupp(namn, (0, 0, 0))
    tra = tra or mat_tra((0.18, 0.09, 0.04), 2, 0.45)
    t = 0.025
    delar = [lada(namn + "_sv", (t, djup, hojd), (-bredd / 2, 0, hojd / 2), tra),
             lada(namn + "_sh", (t, djup, hojd), (bredd / 2, 0, hojd / 2), tra),
             lada(namn + "_bak", (bredd, 0.01, hojd), (0, djup / 2 - 0.005, hojd / 2), tra),
             lada(namn + "_topp", (bredd + 0.06, djup + 0.04, 0.04), (0, -0.01, hojd + 0.02), tra)]
    fack = hojd / hyllor
    for i in range(hyllor + 1):
        z = i * fack if i else 0.06
        delar.append(lada(namn + f"_hylla{i}", (bredd, djup, t), (0, 0, z), tra))
        if i == hyllor:
            break
        x = -bredd / 2 + t
        while x < bredd / 2 - 0.05:
            if rng.random() > fyllnad:
                x += rng.uniform(0.04, 0.12); continue
            bt = rng.uniform(0.018, 0.05); bh = rng.uniform(0.17, min(0.32, fack - 0.04)); bd = rng.uniform(0.13, djup - 0.04)
            if x + bt > bredd / 2 - t:
                break
            lut = 0.0
            delar.append(bok(namn + "_bok", (x + bt / 2, -djup / 2 + bd / 2 + 0.01, z + t / 2 + bh / 2), (bt, bd, bh)))
            x += bt + rng.uniform(0.0, 0.004)
    koppla(delar, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def skrivbord(namn, plats, bredd=1.4, djup=0.75, hojd=0.76, rot_z=0.0, tra=None):
    """Skrivbord med lådhurtsar. Framsidan (där man sitter) mot -Y."""
    g = grupp(namn)
    tra = tra or mat_tra((0.2, 0.1, 0.045), 1.5, 0.3)
    m = mat_metall((0.7, 0.55, 0.3), 0.3)
    delar = [lada(namn + "_skiva", (bredd, djup, 0.04), (0, 0, hojd - 0.02), tra, avfasning=0.008)]
    hb = 0.42
    for s in (-1, 1):
        x = s * (bredd / 2 - hb / 2)
        delar.append(lada(namn + "_hurts", (hb, djup - 0.04, hojd - 0.06), (x, 0.0, (hojd - 0.06) / 2 + 0.02), tra))
        for i in range(3):
            z = 0.12 + i * 0.22
            delar.append(lada(namn + "_lada", (hb - 0.04, 0.02, 0.19), (x, -djup / 2 + 0.01, z + 0.1), tra, avfasning=0.004))
            delar.append(lada(namn + "_handtag", (0.08, 0.02, 0.012), (x, -djup / 2 - 0.006, z + 0.15), m, avfasning=0.003))
    delar.append(lada(namn + "_rygg", (bredd - 2 * hb, 0.02, hojd - 0.2), (0, djup / 2 - 0.03, (hojd - 0.2) / 2 + 0.16), tra))
    koppla(delar, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def stol(namn, plats, rot_z=0.0, tra=None, sits=None):
    """Enkel trästol med stoppad sits. Sitter man på den tittar man mot -Y innan rot_z."""
    g = grupp(namn)
    tra = tra or mat_tra((0.16, 0.08, 0.035), 2, 0.35)
    sits = sits or mat_lader((0.18, 0.06, 0.03))
    d = [lada(namn + "_sits", (0.44, 0.42, 0.06), (0, 0, 0.46), sits, avfasning=0.02)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.append(lada(namn + "_ben", (0.035, 0.035, 0.45), (sx * 0.19, sy * 0.18, 0.225), tra))
    for sx in (-1, 1):
        d.append(lada(namn + "_ryggstod", (0.035, 0.035, 0.5), (sx * 0.19, 0.19, 0.72), tra))
    d.append(lada(namn + "_rygg", (0.4, 0.03, 0.18), (0, 0.19, 0.86), tra, avfasning=0.008))
    koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def lampa_bord(namn, plats, farg_skarm=(0.05, 0.2, 0.1), energi=25, rot_z=0.0):
    """Bankirlampa med grön glasskärm och glödlampa."""
    g = grupp(namn)
    mas = mat_metall((0.7, 0.55, 0.3), 0.25)
    d = [cylinder(namn + "_fot", 0.09, 0.025, (0, 0, 0.0125), mas, avfasning=0.008),
         cylinder(namn + "_stang", 0.01, 0.32, (0, 0.03, 0.17), mas)]
    sk = cylinder(namn + "_skarm", 0.06, 0.32, (0, -0.02, 0.34), mat_lack(farg_skarm, 0.15), rot=(0, math.pi / 2, 0), sidor=24)
    d.append(sk)
    d.append(cylinder(namn + "_glodlampa", 0.02, 0.2, (0, -0.02, 0.31), mat_ljus((1, 0.75, 0.45), 30), rot=(0, math.pi / 2, 0)))
    l = ljus_punkt(namn + "_ljus", (0, -0.03, 0.29), energi, (1, 0.72, 0.42), 0.04)
    d.append(l)
    koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def taklampa(namn, plats, energi=60, farg=(1, 0.78, 0.5), skarm=True):
    g = grupp(namn)
    d = [cylinder(namn + "_sladd", 0.004, 0.6, (0, 0, -0.3), mat_enkel((0.02, 0.02, 0.02), 0.6))]
    if skarm:
        d.append(cylinder(namn + "_skarm", 0.2, 0.18, (0, 0, -0.66), mat_tyg((0.6, 0.5, 0.35), 0.1), radie2=0.09, sidor=32))
    d.append(klot(namn + "_lampa", 0.04, (0, 0, -0.7), mat_ljus(farg, 20)))
    d.append(ljus_punkt(namn + "_ljus", (0, 0, -0.72), energi, farg, 0.06))
    koppla(d, g)
    g.location = plats
    return g


def arkivskap(namn, plats, lador=4, rot_z=0.0, farg=(0.32, 0.34, 0.3)):
    """Arkivskåp i plåt (grönt/grått) med lådor och etiketthållare."""
    g = grupp(namn)
    pl = mat_lack(farg, 0.45)
    m = mat_metall((0.7, 0.7, 0.68), 0.3)
    papper = mat_papper((0.85, 0.82, 0.7))
    h = 0.33 * lador + 0.05
    d = [lada(namn + "_stomme", (0.47, 0.62, h), (0, 0, h / 2), pl, avfasning=0.01)]
    for i in range(lador):
        z = 0.05 + i * 0.33 + 0.16
        d.append(lada(namn + "_lada", (0.43, 0.02, 0.3), (0, -0.315, z), pl, avfasning=0.006))
        d.append(lada(namn + "_grepp", (0.12, 0.03, 0.025), (0, -0.335, z - 0.03), m, avfasning=0.005))
        d.append(lada(namn + "_etikett", (0.08, 0.005, 0.035), (0, -0.33, z + 0.06), papper, avfasning=0))
    koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


# ---------------------------------------------------------------------------
#  Gatumöbler
# ---------------------------------------------------------------------------
def lyktstolpe(namn, plats, hojd=3.6, energi=150, farg=(1.0, 0.72, 0.38), mat=None):
    """Viktoriansk gatlykta i gjutjärn med en lykta överst."""
    g = grupp(namn)
    mat = mat or mat_lack((0.03, 0.035, 0.03), 0.4)
    d = [cylinder(namn + "_fot", 0.16, 0.5, (0, 0, 0.25), mat, radie2=0.1, avfasning=0.01),
         cylinder(namn + "_stolpe", 0.06, hojd - 0.5, (0, 0, 0.5 + (hojd - 0.5) / 2), mat, radie2=0.045),
         cylinder(namn + "_krage", 0.08, 0.06, (0, 0, hojd), mat),
         lada(namn + "_arm", (0.6, 0.03, 0.03), (0, 0, hojd - 0.35), mat)]
    # lyktan
    d.append(cylinder(namn + "_lyktbas", 0.12, 0.06, (0, 0, hojd + 0.05), mat, radie2=0.16, sidor=4))
    d.append(cylinder(namn + "_lyktglas", 0.16, 0.42, (0, 0, hojd + 0.29), mat_ljus(farg, 6), radie2=0.2, sidor=4))
    d.append(cylinder(namn + "_lykttak", 0.24, 0.16, (0, 0, hojd + 0.58), mat, radie2=0.02, sidor=4))
    d.append(ljus_punkt(namn + "_ljus", (0, 0, hojd + 0.28), energi, farg, 0.12))
    koppla(d, g)
    g.location = plats
    return g


def bil(namn, plats, rot_z=0.0, farg=(0.05, 0.06, 0.07), lyktor=False, langd=4.2):
    """En rundad bil från tidigt 60-tal (ingen särskild modell)."""
    g = grupp(namn)
    lack = mat_lack(farg, 0.2)
    krom = mat_metall((0.85, 0.85, 0.85), 0.12)
    gummi = mat_enkel((0.02, 0.02, 0.02), 0.8)
    rut = mat_glas((0.4, 0.45, 0.5), 0.05)
    b = 1.65
    d = []
    kaross = lada(namn + "_kaross", (langd, b, 0.62), (0, 0, 0.62), lack, avfasning=0.18)
    sub = kaross.modifiers.new("jämn", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    _jamn(kaross); d.append(kaross)
    hytt = lada(namn + "_hytt", (langd * 0.5, b * 0.86, 0.5), (-0.15, 0, 1.12), lack, avfasning=0.14)
    sub = hytt.modifiers.new("jämn", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    _jamn(hytt); d.append(hytt)
    ruta = lada(namn + "_rutor", (langd * 0.48, b * 0.88, 0.36), (-0.15, 0, 1.15), rut, avfasning=0.1)
    sub = ruta.modifiers.new("jämn", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    _jamn(ruta); d.append(ruta)
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.append(cylinder(namn + "_hjul", 0.33, 0.22, (sx * langd * 0.32, sy * (b / 2 - 0.08), 0.33), gummi, rot=(math.pi / 2, 0, 0)))
            d.append(cylinder(namn + "_nav", 0.16, 0.23, (sx * langd * 0.32, sy * (b / 2 - 0.08), 0.33), krom, rot=(math.pi / 2, 0, 0)))
    for sx in (-1, 1):
        d.append(lada(namn + "_stotfangare", (0.08, b + 0.05, 0.12), (sx * (langd / 2 + 0.02), 0, 0.42), krom, avfasning=0.03))
    for sy in (-1, 1):
        fram = cylinder(namn + "_lykta", 0.09, 0.05, (langd / 2 + 0.01, sy * 0.55, 0.72),
                        mat_ljus((1, 0.9, 0.7), 30) if lyktor else krom, rot=(0, math.pi / 2, 0))
        d.append(fram)
        d.append(lada(namn + "_baklykta", (0.03, 0.12, 0.08), (-langd / 2 - 0.01, sy * 0.6, 0.72),
                      mat_ljus((1, 0.05, 0.02), 4) if lyktor else mat_lack((0.4, 0.02, 0.02), 0.2)))
        if lyktor:
            d.append(ljus_spot(namn + "_strålkastare", (langd / 2 + 0.1, sy * 0.55, 0.72), (langd / 2 + 10, sy * 0.8, 0.2), 900, (1, 0.9, 0.7), 50, 0.6))
    koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


# ---------------------------------------------------------------------------
#  Människor (stiliserade figurer som läses som personer i motljus, dimma och halvdunkel)
# ---------------------------------------------------------------------------
def _skinn(namn, punkter, kanter, radier, mat, nivaer=2):
    """Ett organiskt nät av en "skelettlinje" med Skin-modifieraren. radier = [(rx, ry), ...] per punkt."""
    me = bpy.data.meshes.new(namn)
    me.from_pydata([tuple(p) for p in punkter], kanter, [])
    o = bpy.data.objects.new(namn, me)
    _lank(o)
    sk = o.modifiers.new("skinn", "SKIN")
    sk.use_smooth_shade = True
    for i, r in enumerate(radier):
        me.skin_vertices[0].data[i].radius = r
    me.skin_vertices[0].data[0].use_root = True
    sub = o.modifiers.new("jämn", "SUBSURF")
    sub.levels = 1
    sub.render_levels = nivaer
    if mat:
        me.materials.append(mat)
    return o


def figur(namn, plats, rot_z=0.0, hojd=1.78, rock=(0.12, 0.12, 0.13), hatt=True, hattfarg=(0.08, 0.08, 0.08),
          hud=(0.6, 0.42, 0.33), har=(0.12, 0.09, 0.06), sitter=False, kjol=False, scarf=None, armar="ner",
          axelbredd=1.0, harlangd=0.0, glasogon=False, byxor=None, rocklangd=1.0, huvudvridning=0.0, handskar=False, krage=True):
    """En person i rock (organisk form med Skin-modifieraren). Står med ansiktet mot -Y innan rot_z.
    sitter=True: sitter med sitthöjd 0.46 (på en bänk eller stol).
    armar: "ner", "fram" (håller en tidning eller bok framför sig), "bord" (underarmarna på ett bord),
    "fickor" (händerna i rockfickorna). handskar=True: svarta läderhandskar. krage=True: uppfälld rockkrage. kjol=True: kjol och strumpor i stället för byxor.
    harlangd > 0 ger längre hår (t.ex. 0.6 för uppsatt eller axellångt hår)."""
    k = hojd / 1.78
    a = axelbredd
    rm = mat_tyg(rock, 0.15)
    hm = mat_hud(hud)
    sko = mat_lader((0.02, 0.015, 0.01), 0.3)
    byx = mat_tyg(byxor or _morka(rock, 0.6), 0.1)
    d = []
    V = lambda x, y, z: Vector((x * k, y * k, z * k))
    # --- ben ---
    if sitter:
        hz = 0.5
        ben = []
        for s in (-1, 1):
            ben.append([V(s * 0.1, 0.0, hz), V(s * 0.11, -0.44, hz + 0.04), V(s * 0.11, -0.48, 0.09)])
        fot = [V(s * 0.11, -0.6, 0.04) for s in (-1, 1)]
    else:
        hz = 0.92
        ben = [[V(s * 0.1, 0, hz), V(s * 0.1, 0.0, 0.5), V(s * 0.1, 0.02, 0.09)] for s in (-1, 1)]
        fot = [V(s * 0.1, -0.1, 0.04) for s in (-1, 1)]
    for i, b in enumerate(ben):
        rr = [(0.085 * k, 0.085 * k), (0.06 * k, 0.06 * k), (0.045 * k, 0.045 * k)]
        if kjol:
            m_ben = mat_tyg((0.2, 0.15, 0.12), 0.3)   # strumpor
        else:
            m_ben = byx
        d.append(_skinn(namn + "_ben", b, [(0, 1), (1, 2)], rr, m_ben))
        f = fot[i]
        d.append(lada(namn + "_sko", (0.095 * k, 0.26 * k, 0.085 * k), ((b[2] + f) / 2) + V(0, -0.02, -0.04) * 0 + Vector((0, 0, -0.01 * k)),
                      sko, avfasning=0.035))
    # --- bål, rock och armar ---
    if sitter:
        midja, brost, axz = V(0, 0.02, 0.72), V(0, 0.02, 0.98), 1.1
        fall = [V(0, -0.2, 0.58), V(0, -0.42, 0.52)]        # rockskörtet över låren
    else:
        midja, brost, axz = V(0, 0.0, 1.08), V(0, 0.0, 1.33), 1.44
        fall = [V(0, 0.0, 0.92 - 0.47 * rocklangd + 0.47), V(0, 0.01, 0.92 - 0.47 * rocklangd)]
    nacke = Vector((0, brost.y, (axz + 0.05) * k))
    axlar = [Vector((s * 0.215 * k * a, brost.y + 0.01 * k, (axz - 0.01) * k)) for s in (-1, 1)]
    pts = [fall[1], fall[0], midja, brost, nacke, axlar[0], axlar[1]]
    kanter = [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5), (3, 6)]
    rad = [(0.25 * k * a, 0.19 * k), (0.2 * k * a, 0.15 * k), (0.165 * k * a, 0.12 * k), (0.19 * k * a, 0.12 * k),
           (0.065 * k, 0.065 * k), (0.075 * k, 0.07 * k), (0.075 * k, 0.07 * k)]
    if sitter:
        rad[0] = (0.22 * k * a, 0.08 * k); rad[1] = (0.21 * k * a, 0.1 * k)
    # armarnas leder
    for s, ax in zip((-1, 1), axlar):
        if armar == "ner":
            arm = [ax + V(s * 0.03, 0.02, -0.29), ax + V(s * 0.05, -0.02, -0.56)]
        elif armar == "fickor":
            arm = [ax + V(s * 0.06, 0.03, -0.28), ax + V(s * 0.0, -0.08, -0.48)]
        elif armar == "fram":
            arm = [ax + V(s * 0.03, -0.05, -0.27), ax + V(-s * 0.08, -0.33, -0.2)]
        else:  # bord
            arm = [ax + V(s * 0.04, -0.12, -0.26), ax + V(-s * 0.06, -0.42, -0.25)]
        i0 = len(pts)
        pts += arm
        kanter += [(5 if s < 0 else 6, i0), (i0, i0 + 1)]
        rad += [(0.06 * k, 0.06 * k), (0.048 * k, 0.048 * k)]
        if armar != "fickor":
            hand = arm[1] + (arm[1] - arm[0]).normalized() * 0.06 * k
            d.append(klot(namn + "_hand", 0.04 * k, hand, sko if handskar else hm, skala=(0.7, 0.5, 1.0)))
    kropp = _skinn(namn + "_rock", pts, kanter, rad, rm)
    d.append(kropp)
    # krage / halsduk
    if krage:
        kr = cylinder(namn + "_krage", 0.1 * k, 0.13 * k, nacke + V(0, 0.005, 0.03), rm, radie2=0.085 * k, sidor=32)
        kr.scale = (1.0, 0.85, 1.0)
        d.append(kr)
    if scarf:
        d.append(cylinder(namn + "_halsduk", 0.075 * k, 0.07 * k, nacke + V(0, -0.005, 0.02), mat_tyg(scarf, 0.2), radie2=0.065 * k, sidor=24))
    # knappar och fickor
    knapp = mat_lack(_morka(rock, 0.4), 0.3)
    if not sitter:
        for i in range(3):
            d.append(klot(namn + "_knapp", 0.011 * k, brost + V(0.04, -0.118, -0.06 - i * 0.14), knapp, skala=(1, 0.4, 1)))
        for s_ in (-1, 1):
            d.append(lada(namn + "_ficklock", (0.12 * k, 0.02 * k, 0.04 * k), midja + V(s_ * 0.12, -0.115, -0.1), rm, rot=(0.15, 0, -s_ * 0.25), avfasning=0.008))
    hals = cylinder(namn + "_hals", 0.048 * k, 0.1 * k, nacke + V(0, 0, 0.05), hm, sidor=16)
    d.append(hals)
    # --- huvud ---
    hc = nacke + V(0, -0.01, 0.19)
    huvud = grupp(namn + "_huvudgrupp", hc)
    hd = [klot(namn + "_huvud", 0.1 * k, hc, hm, skala=(0.86, 0.98, 1.13), delning=4),
          klot(namn + "_kake", 0.07 * k, hc + V(0, -0.035, -0.07), hm, skala=(0.95, 0.9, 0.8)),
          klot(namn + "_nasa", 0.02 * k, hc + V(0, -0.098, -0.005), hm, skala=(0.7, 1.0, 1.5))]
    for s in (-1, 1):
        hd.append(klot(namn + "_ora", 0.024 * k, hc + V(s * 0.087, 0.0, 0.0), hm, skala=(0.45, 0.85, 1.25)))
        hd.append(klot(namn + "_ogonhala", 0.016 * k, hc + V(s * 0.034, -0.086, 0.02), mat_enkel(_morka(hud, 0.45), 0.6), skala=(1.2, 0.45, 0.6)))
        hd.append(lada(namn + "_ogonbryn", (0.03 * k, 0.008 * k, 0.006 * k), hc + V(s * 0.035, -0.093, 0.042), mat_tyg(har, 0.1), rot=(0, s * 0.15, 0), avfasning=0.002))
    hd.append(klot(namn + "_har", 0.104 * k, hc + V(0, 0.012, 0.03), mat_tyg(har, 0.1, 800), skala=(0.9, 1.0, 1.0 + harlangd * 0.5)))
    if harlangd > 0.3:
        hd.append(klot(namn + "_harnacke", 0.09 * k, hc + V(0, 0.04, -0.06 - harlangd * 0.05), mat_tyg(har, 0.1, 800), skala=(1.05, 0.8, 0.6 + harlangd * 0.4)))
    if glasogon:
        gm = mat_metall((0.12, 0.1, 0.08), 0.3)
        for s in (-1, 1):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.02 * k, minor_radius=0.0025 * k, location=hc + V(s * 0.036, -0.1, 0.02),
                                             rotation=(math.pi / 2, 0, 0), major_segments=24, minor_segments=6)
            r = bpy.context.object; r.name = namn + "_glasring"; r.data.materials.append(gm); _jamn(r)
            hd.append(r)
        hd.append(lada(namn + "_glasbrygga", (0.025 * k, 0.003 * k, 0.003 * k), hc + V(0, -0.102, 0.024), gm, avfasning=0))
    if hatt:
        hm2 = mat_tyg(hattfarg, 0.1, 500)
        hb = cylinder(namn + "_hattbratte", 0.16 * k, 0.01 * k, hc + V(0, 0, 0.075), hm2, sidor=48)
        hb.scale = (1.0, 1.12, 1.0)
        hd.append(hb)
        hk = cylinder(namn + "_hattkulle", 0.095 * k, 0.12 * k, hc + V(0, 0.005, 0.135), hm2, radie2=0.08 * k, sidor=48)
        hk.scale = (0.92, 1.08, 1.0)
        hd.append(hk)
        hd.append(cylinder(namn + "_hattband", 0.096 * k, 0.025 * k, hc + V(0, 0.005, 0.09), mat_tyg((0.02, 0.02, 0.02), 0.1), sidor=48))
    koppla(hd, huvud)
    huvud.rotation_euler = (0, 0, huvudvridning)
    d.append(huvud)
    g = grupp(namn)
    koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def bank(namn, plats, rot_z=0.0, langd=1.8):
    """Parkbänk i trä och gjutjärn. Man sitter vänd mot -Y innan rot_z."""
    g = grupp(namn)
    tra = mat_tra((0.2, 0.13, 0.07), 1.5, 0.6)
    jarn = mat_lack((0.03, 0.03, 0.03), 0.5)
    d = []
    for i in range(4):
        d.append(lada(namn + "_sitt", (langd, 0.09, 0.035), (0, -0.2 + i * 0.11, 0.45), tra, avfasning=0.008))
    for i in range(3):
        d.append(lada(namn + "_rygg", (langd, 0.035, 0.09), (0, 0.2 + i * 0.03, 0.62 + i * 0.12), tra, rot=(-0.25, 0, 0), avfasning=0.008))
    for s in (-1, 1):
        x = s * (langd / 2 - 0.12)
        d.append(lada(namn + "_ben", (0.05, 0.5, 0.05), (x, 0, 0.43), jarn))
        d.append(lada(namn + "_framben", (0.05, 0.05, 0.45), (x, -0.22, 0.22), jarn))
        d.append(lada(namn + "_bakben", (0.05, 0.05, 0.95), (x, 0.24, 0.47), jarn, rot=(-0.2, 0, 0)))
        d.append(lada(namn + "_armstod", (0.05, 0.45, 0.04), (x, -0.02, 0.66), jarn))
    koppla(d, g)
    g.location = plats
    g.rotation_euler = (0, 0, rot_z)
    return g


def tradgren(namn, plats, hojd=8.0, spridning=4.0, grenar=40, mat=None, seed=0):
    """Ett kalt vinterträd av cylindrar (rekursiva grenar)."""
    r = random.Random(seed)
    mat = mat or mat_tra((0.05, 0.045, 0.04), 3, 0.9)
    g = grupp(namn)
    d = []

    def gren(start, rikt, langd, radie, niva):
        slut = start + rikt * langd
        c = cylinder(namn + "_gren", radie, langd, (start + slut) / 2, mat, radie2=radie * 0.7, sidor=8)
        c.rotation_euler = rikt.to_track_quat("Z", "Y").to_euler()
        d.append(c)
        if niva >= 4 or radie < 0.012:
            return
        for _ in range(r.randint(2, 3)):
            nr = (rikt + Vector((r.uniform(-0.9, 0.9), r.uniform(-0.9, 0.9), r.uniform(-0.1, 0.6)))).normalized()
            gren(slut, nr, langd * r.uniform(0.55, 0.75), radie * 0.62, niva + 1)

    stam = hojd * 0.35
    gren(Vector((0, 0, 0)), Vector((0, 0, 1)), stam, 0.18 * hojd / 8, 0)
    koppla(d, g)
    g.location = plats
    return g
