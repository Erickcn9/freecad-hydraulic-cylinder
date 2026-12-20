import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from hydraulic_cylinder import size_cylinder, speed

def test_reference_case():
    r = size_cylinder(100_000, 16, 500)   # 100 kN @ 16 MPa, 500 mm stroke
    assert r["bore_mm"] == 100           # needs 91.5 mm -> next standard 100
    assert r["push_force_n"] >= 100_000
    assert r["buckling_safety_actual"] >= 3.0
    assert r["pull_force_n"] < r["push_force_n"]

def test_long_stroke_bumps_rod():
    short = size_cylinder(50_000, 16, 300)
    long = size_cylinder(50_000, 16, 3000)
    assert long["rod_mm"] > short["rod_mm"]

def test_speed():
    assert abs(speed(60, 100) - 127.3) < 0.5      # 60 L/min into Ø100 bore
    assert speed(60, 100, 70) > speed(60, 100)    # annulus side is faster

if __name__ == "__main__":
    test_reference_case(); test_long_stroke_bumps_rod(); test_speed()
    print("3/3 passed")
