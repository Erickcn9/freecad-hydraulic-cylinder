# FreeCAD Hydraulic Cylinder Sizing

Size a hydraulic cylinder from required force, working pressure and stroke —
standard bore/rod selection with a rod-buckling check — and generate a
parametric solid in FreeCAD.

## Use

```bash
python3 hydraulic_cylinder.py 100000 16 500   # force N, pressure MPa, stroke mm
```

```json
{"bore_mm": 100, "rod_mm": 70, "push_force_n": 119381, "pull_force_n": 60884,
 "buckling_safety_actual": 81.85, "oil_volume_extend_l": 3.927}
```

In FreeCAD, run `freecad_macro.py` as a macro to build the barrel + rod solid
from the same inputs.

## What it checks

- Next standard bore above the theoretical diameter (95% efficiency default)
- Rod diameter from ratio, bumped up until Euler buckling safety ≥ 3
  (end-condition factor configurable)
- Push/pull force, oil volumes; piston speed from flow

## Roadmap

- [ ] Workbench GUI panel instead of macro inputs
- [ ] Mounting styles (flange / clevis / trunnion) and port positions
- [ ] Seal groove dimensions per bore/rod
- [ ] BOM export (barrel tube, rod stock, seal kit)

MIT licensed. Contributions welcome.
