"""Renderar äventyrets scener med Blender (Cycles).

  <python med bpy> aventyr/orfeus/verktyg/rendera.py [scen ...] [--snabb] [--karta]

Utan scennamn renderas alla. --snabb ger halv upplösning och få samplingar (provbilder),
--karta sparar en bild av klickytorna i aventyr/orfeus/.tmp_render/.
Scenerna finns i scener_*.py, var och en med en dict SCENER = { namn: funktion(F) }.
"""
import importlib
import sys
from pathlib import Path

HAR = Path(__file__).resolve().parent
sys.path.insert(0, str(HAR))
sys.path.insert(0, str(HAR.parent.parent.parent / "motor" / "verktyg"))
import foto as F  # noqa: E402

F.UT = HAR.parent / "bilder"

SCENER = {}
for fil in sorted(HAR.glob("scener_*.py")):
    mod = importlib.import_module(fil.stem)
    SCENER.update(getattr(mod, "SCENER", {}))

if __name__ == "__main__":
    namn = [a for a in sys.argv[1:] if not a.startswith("--")] or list(SCENER)
    for n in namn:
        if n not in SCENER:
            sys.exit(f"Okänd scen: {n}. Finns: {', '.join(SCENER)}")
        F.ny_scen()
        res = SCENER[n](F) or {}
        if res.get("bredd"):
            F.BREDD, F.HOJD = res["bredd"], res["hojd"]
            import bpy
            bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = F.BREDD, F.HOJD
        F.rendera(res.get("filnamn", n), res.get("gradering"))
        F.BREDD, F.HOJD = 1280, 800
