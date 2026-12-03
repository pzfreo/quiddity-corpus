# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Clevis" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Clevis: slotted block with a cross pin hole and a blind hole in the base.

Frame: bottom face on z = 0, block centred on the Z axis; the slot is open
along Y and the cross hole runs along X through both cheeks.
"""
from pathlib import Path
from build123d import Box, Cylinder, Pos, Rot, Align, export_step

WIDTH = 40.0        # across the cheeks (X)
DEPTH = 30.0        # Y
HEIGHT = 50.0       # Z
SLOT_W = 16.0
SLOT_DEPTH = 30.0   # from the top
PIN_D = 12.0
PIN_FROM_TOP = 15.0
BASE_HOLE_D = 10.2
BASE_HOLE_DEPTH = 18.0  # flat-bottomed, as drawn


def build():
    part = Box(WIDTH, DEPTH, HEIGHT, align=(Align.CENTER, Align.CENTER, Align.MIN))
    part -= Pos(0, 0, HEIGHT - SLOT_DEPTH) * Box(SLOT_W, DEPTH + 2, SLOT_DEPTH + 1,
                                                  align=(Align.CENTER, Align.CENTER, Align.MIN))
    part -= Pos(0, 0, HEIGHT - PIN_FROM_TOP) * Rot(0, 90, 0) * Cylinder(PIN_D / 2, WIDTH + 2)
    part -= Cylinder(BASE_HOLE_D / 2, BASE_HOLE_DEPTH, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
