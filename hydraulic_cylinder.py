"""Hydraulic cylinder sizing core (no FreeCAD dependency).

Sizes bore/rod from required force and working pressure, picks the next
standard bore, and checks rod buckling (Euler, pinned-pinned by default).
All units: mm, MPa (= N/mm^2), N, L/min.
"""
import math

STANDARD_BORES = [25, 32, 40, 50, 63, 80, 100, 125, 160, 200, 250, 320]
STANDARD_RODS = [12, 16, 20, 25, 28, 32, 36, 40, 45, 50, 56, 63, 70, 80, 90, 100, 110, 125, 140, 160, 180, 200, 220]
STEEL_E_MPA = 210_000.0


def _next_standard(value, table):
    for item in table:
        if item >= value:
            return item
    raise ValueError(f"required size {value:.1f} mm exceeds standard table max {table[-1]} mm")


def size_cylinder(force_n, pressure_mpa, stroke_mm, rod_ratio=0.7,
                  efficiency=0.95, buckling_safety=3.0, end_factor=1.0):
    """Return a dict with standard bore/rod and verification numbers.

    rod_ratio: initial rod/bore guess, bumped up if buckling fails.
    end_factor: effective-length factor K (1.0 pinned-pinned, 0.7 fixed-pinned,
    0.5 fixed-fixed, 2.0 fixed-free).
    """
    if force_n <= 0 or pressure_mpa <= 0 or stroke_mm <= 0:
        raise ValueError("force, pressure and stroke must be positive")
    if not 0 < efficiency <= 1:
        raise ValueError("efficiency must be in (0, 1]")

    area_needed = force_n / (pressure_mpa * efficiency)          # mm^2
    bore_needed = math.sqrt(4 * area_needed / math.pi)
    bore = _next_standard(bore_needed, STANDARD_BORES)
    bore_area = math.pi * bore ** 2 / 4
    push_force = pressure_mpa * bore_area * efficiency

    rod = _next_standard(bore * rod_ratio, STANDARD_RODS)
    while True:
        rod_area = math.pi * rod ** 2 / 4
        inertia = math.pi * rod ** 4 / 64                        # mm^4
        critical = math.pi ** 2 * STEEL_E_MPA * inertia / (end_factor * stroke_mm) ** 2
        if critical >= buckling_safety * push_force:
            break
        bigger = [r for r in STANDARD_RODS if r > rod]
        if not bigger:
            raise ValueError("no standard rod passes buckling for this stroke/force")
        rod = bigger[0]

    pull_force = pressure_mpa * (bore_area - rod_area) * efficiency
    return {
        "bore_mm": bore,
        "rod_mm": rod,
        "stroke_mm": stroke_mm,
        "pressure_mpa": pressure_mpa,
        "push_force_n": round(push_force),
        "pull_force_n": round(pull_force),
        "buckling_critical_n": round(critical),
        "buckling_safety_actual": round(critical / push_force, 2),
        "oil_volume_extend_l": round(bore_area * stroke_mm / 1e6, 3),
        "oil_volume_retract_l": round((bore_area - rod_area) * stroke_mm / 1e6, 3),
    }


def speed(flow_l_min, bore_mm, rod_mm=None):
    """Piston speed mm/s for a given flow; rod_mm given = retract side."""
    area = math.pi * bore_mm ** 2 / 4
    if rod_mm:
        area -= math.pi * rod_mm ** 2 / 4
    return flow_l_min * 1e6 / 60 / area


if __name__ == "__main__":
    import json, sys
    f, p, s = (float(x) for x in sys.argv[1:4]) if len(sys.argv) == 4 else (100_000, 16, 500)
    print(json.dumps(size_cylinder(f, p, s), indent=2))
