# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Pipe flange" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Pipe flange: hub, flange with four bolt holes and a raised face.

Frame: axis on Z, z = 0 on the hub's end face, raised face at the top.
"""
import math
from pathlib import Path
from build123d import Cylinder, Pos, Align, export_step

HUB_D = 70.0
HUB_H = 12.0
FLANGE_D = 130.0
FLANGE_T = 16.0
FACE_D = 78.0           # raised face
OVERALL = 30.0
BORE_D = 49.0
BOLT_PCD = 100.0
BOLT_D = 18.0
BOLTS = 4               # at 45 degrees to the view axes, as drawn


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    face_h = OVERALL - HUB_H - FLANGE_T
    part = Cylinder(HUB_D / 2, HUB_H, align=c)
    part += Pos(0, 0, HUB_H) * Cylinder(FLANGE_D / 2, FLANGE_T, align=c)
    part += Pos(0, 0, HUB_H + FLANGE_T) * Cylinder(FACE_D / 2, face_h, align=c)
    part -= Pos(0, 0, -1) * Cylinder(BORE_D / 2, OVERALL + 2, align=c)
    for i in range(BOLTS):
        a = math.radians(45 + i * 360 / BOLTS)
        part -= Pos(BOLT_PCD / 2 * math.cos(a), BOLT_PCD / 2 * math.sin(a), -1) * Cylinder(
            BOLT_D / 2, OVERALL + 2, align=c)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
