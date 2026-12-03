# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Split shaft collar" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Split shaft collar with a clamp screw across the split.

Threads are not modelled: the M5 tapped hole is its Ø4.2 tapping-drill size,
as drawn in the section.
Frame: collar axis on Z, z = 0 the middle plane; the split is on +Y; the
clamp screw axis is parallel to X at y = 15, the counterbore on +X.
"""
from pathlib import Path
from build123d import Box, Cylinder, Pos, Rot, Align, export_step

OD = 40.0
BORE_D = 20.0
WIDTH = 12.0            # axial
SPLIT_W = 1.5
SCREW_Y = 15.0          # clamp screw axis above the collar axis, on the middle plane
TAP_D = 4.2             # M5 tapping drill, as drawn
TAP_END = 12.0          # tapped hole ends 12 from the split centre (-X side)
CLEAR_D = 5.5
CB_D = 9.5
CB_START = 9.0          # counterbore starts 9 from the split centre (+X side)


def xcyl(d, x0, x1):
    """Cylinder of diameter d along X from x0 to x1 on the screw axis."""
    return Pos(x0, SCREW_Y, 0) * Rot(0, 90, 0) * Cylinder(d / 2, x1 - x0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def build():
    part = Cylinder(OD / 2, WIDTH) - Cylinder(BORE_D / 2, WIDTH + 2)
    part -= Box(SPLIT_W, OD, WIDTH + 2, align=(Align.CENTER, Align.MIN, Align.CENTER))
    part -= xcyl(TAP_D, -TAP_END, 0)
    part -= xcyl(CLEAR_D, 0, CB_START + 1)
    part -= xcyl(CB_D, CB_START, OD)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
