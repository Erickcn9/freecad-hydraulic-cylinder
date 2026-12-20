"""FreeCAD macro: build a parametric hydraulic cylinder solid.

Run inside FreeCAD (Macro > Macros) or: freecadcmd freecad_macro.py
Edit the three inputs below; sizing comes from hydraulic_cylinder.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hydraulic_cylinder import size_cylinder

FORCE_N, PRESSURE_MPA, STROKE_MM = 100_000, 16, 500

spec = size_cylinder(FORCE_N, PRESSURE_MPA, STROKE_MM)
print(spec)

import FreeCAD as App
import Part

doc = App.newDocument("HydraulicCylinder")
bore, rod, stroke = spec["bore_mm"], spec["rod_mm"], spec["stroke_mm"]
wall, cap = max(6.0, bore * 0.08), max(15.0, bore * 0.25)

barrel = Part.makeCylinder(bore / 2 + wall, stroke + 2 * cap)
bore_cut = Part.makeCylinder(bore / 2, stroke + 2 * cap)
rod_solid = Part.makeCylinder(rod / 2, stroke + cap + 80)
rod_solid.translate(App.Vector(0, 0, cap))

for name, shape in [("Barrel", barrel.cut(bore_cut)), ("Rod", rod_solid)]:
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
doc.recompute()
