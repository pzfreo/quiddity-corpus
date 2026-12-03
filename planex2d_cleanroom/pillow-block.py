# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Pillow block" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Pillow block: base plate with two bolt holes and an arched bearing housing.

Frame: z up from the bottom face, the bore axis along Y, centred in X and Y.
"""
from pathlib import Path
from build123d import Box, Cylinder, Pos, Rot, Align, export_step

BASE_L = 140.0
BASE_W = 45.0          # also the housing's length along the bore
BASE_T = 16.0
ARCH_R = 30.0          # housing is 60 wide with an R30 top
BORE_D = 40.0
BORE_Z = 50.0          # bore axis above the bottom face
BOLT_D = 13.5
BOLT_PITCH = 110.0
OIL_D = 6.0            # vertical, from the top into the bore


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    part = Box(BASE_L, BASE_W, BASE_T, align=c)
    part += Box(2 * ARCH_R, BASE_W, BORE_Z, align=c)
    part += Pos(0, 0, BORE_Z) * Rot(90, 0, 0) * Cylinder(ARCH_R, BASE_W)
    part -= Pos(0, 0, BORE_Z) * Rot(90, 0, 0) * Cylinder(BORE_D / 2, BASE_W + 2)
    for x in (-BOLT_PITCH / 2, BOLT_PITCH / 2):
        part -= Pos(x, 0, -1) * Cylinder(BOLT_D / 2, BASE_T + 2, align=c)
    part -= Pos(0, 0, BORE_Z) * Cylinder(OIL_D / 2, ARCH_R + 1, align=c)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
