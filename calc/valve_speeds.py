#!/usr/bin/env python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""When does each neck on the test disc open, and what does the spin do to the disc?

Plain Python, no packages. Run:  python3 calc/valve_speeds.py
These are hand formulas, not a simulation or a measurement. Please try to prove them wrong.

A narrow water-repellent neck holds liquid back until spinning pushes hard enough.
  push  = density * speed^2 * (outer radius^2 - inner radius^2) / 2
  hold  = surface tension * (how strongly each wall repels the liquid / channel size)
The neck opens when push beats hold. "low" assumes the liquid only has to creep along
the walls at 105 degrees. "high" assumes it must bulge out of a sharp mouth at 115.
"""
from math import cos, pi, radians, sqrt

NECK_R = 17.0            # mm, radius where the neck starts
DEPTH = 0.3              # mm
WIDTHS = (0.50, 0.35, 0.20)
# Radius of the liquid surface in the inlet, measured from test-disc.step.
SURFACE = {80: 13.50, 89: 13.01, 98: 12.47}  # uL loaded: mm
LIQUIDS = {"blood": (0.055, 1050), "dyed water": (0.072, 1000)}  # N/m, kg/m3 (assumed)


def c(deg):
    return cos(radians(deg))


def opening_rpm(pressure, inner, density):
    if pressure <= 0:
        return 0.0
    return sqrt(2 * pressure / (density * (NECK_R**2 - inner**2) * 1e-6)) * 30 / pi


def hold(tension, width, wall=105, film=None):
    """Pressure in Pa. `film` is the drop angle on the sealing film, one of the four walls."""
    film = wall if film is None else film
    return -tension * ((c(wall) + c(film)) / (DEPTH * 1e-3) + 2 * c(wall) / (width * 1e-3))


def hold_sharp(tension, width, wall=115):
    return tension * (2 / (width * 1e-3) - 2 * c(wall) / (DEPTH * 1e-3))


if __name__ == "__main__":
    for name, (tension, density) in LIQUIDS.items():
        print(f"\n{name}: neck opens at (rpm)")
        for width in WIDTHS:
            row = []
            for load, r in SURFACE.items():
                low = opening_rpm(hold(tension, width), r, density)
                high = opening_rpm(hold_sharp(tension, width), r, density)
                wet = opening_rpm(hold(tension, width, film=70), r, density)
                row.append(f"{load} uL {low:4.0f}-{high:4.0f} (wettable film: {wet:3.0f})")
            print(f"  {width:.2f} mm  " + "   ".join(row))

    print("\ndisc, 27.5 g, 80 mm across")
    outer, bore, density, poisson, mass = 0.040, 0.00755, 1190, 0.37, 0.0275
    for rpm in (3000, 3300):
        w = rpm * 2 * pi / 60
        stress = (3 + poisson) / 4 * density * w**2 * (outer**2 + (1 - poisson) / (3 + poisson) * bore**2) / 1e6
        energy = 0.25 * mass * (outer**2 + bore**2) * w**2
        print(f"  {rpm} rpm: stress at the hole {stress:.2f} MPa, energy {energy:.1f} J, rim {w * outer:.1f} m/s")
