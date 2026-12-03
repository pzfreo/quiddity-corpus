# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Hex standoff" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Hex standoff: 7 AF hex body, M4 male stud on top, M4 tapped hole underneath.

Threads are not modelled: the stud is its Ø4 major diameter and the tapped
hole is its Ø3.3 tapping-drill diameter, as drawn in the section.
Frame: z up from the bottom face, axis on Z; hex flats parallel to the YZ plane.
"""
from pathlib import Path
from build123d import RegularPolygon, extrude, Cylinder, Pos, Align, export_step

HEX_AF = 7.0
BODY_H = 15.0
STUD_D = 4.0            # M4, major diameter
STUD_L = 6.0
HOLE_D = 3.3            # M4 tapping drill, as drawn
HOLE_DEPTH = 8.0


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    # major_radius=False: radius is the inradius (half the across-flats size); rotation puts vertices on +/-Y
    body = extrude(RegularPolygon(HEX_AF / 2, 6, major_radius=False, rotation=30), BODY_H)
    part = body + Pos(0, 0, BODY_H) * Cylinder(STUD_D / 2, STUD_L, align=c)
    part -= Pos(0, 0, -1) * Cylinder(HOLE_D / 2, HOLE_DEPTH + 1, align=c)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
