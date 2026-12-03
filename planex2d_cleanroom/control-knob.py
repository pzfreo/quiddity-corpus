# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Control knob" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Control knob: revolved body (cylindrical skirt, spline flank through the
tabulated points, R57.25 dome), twelve Ø5 flutes and a D-shaped bore.

Frame: axis on Z, z = 0 on the bottom face; one flute centred on +X; the
bore's flat faces -Y.
"""
import math
from pathlib import Path
from build123d import (BuildSketch, BuildLine, Line, Spline, ThreePointArc, make_face, revolve,
                       Axis, Plane, Cylinder, Box, Pos, Align, export_step)

BASE_D = 36.0
SKIRT_H = 4.0
FLANK = [(17.6, 8.0), (16.6, 12.0), (15.0, 16.0)]   # P1..P3 as (r, z)
HEIGHT = 18.0
DOME_R = 57.25
FLUTES = 12
FLUTE_D = 5.0
FLUTE_PCD = 37.0
BORE_D = 6.0
BORE_FLAT = 4.5         # from the flat to the far side of the bore
BORE_DEPTH = 12.0


def build():
    r0 = BASE_D / 2
    p3 = FLANK[-1]
    dc = HEIGHT - DOME_R            # dome centre on the axis
    am = math.atan2(p3[1] - dc, p3[0]) / 2 + math.pi / 4  # halfway between P3 and the top
    dome_mid = (DOME_R * math.cos(am), dc + DOME_R * math.sin(am))
    with BuildSketch(Plane.XZ) as sk:
        with BuildLine():
            Line((0, 0), (r0, 0))
            Line((r0, 0), (r0, SKIRT_H))
            Spline((r0, SKIRT_H), *FLANK)
            ThreePointArc(p3, dome_mid, (0, HEIGHT))
            Line((0, HEIGHT), (0, 0))
        make_face()
    body = revolve(sk.sketch, axis=Axis.Z)
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    for i in range(FLUTES):
        a = math.radians(i * 360 / FLUTES)
        body -= Pos(FLUTE_PCD / 2 * math.cos(a), FLUTE_PCD / 2 * math.sin(a), -1) * Cylinder(
            FLUTE_D / 2, HEIGHT + 2, align=c)
    flat = BORE_FLAT - BORE_D / 2   # flat is this far from the axis
    bore = Pos(0, 0, -1) * Cylinder(BORE_D / 2, BORE_DEPTH + 1, align=c)
    bore -= Pos(0, -flat, -2) * Box(BORE_D, BORE_D, BORE_DEPTH + 4, align=(Align.CENTER, Align.MAX, Align.MIN))
    return body - bore


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
