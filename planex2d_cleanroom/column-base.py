# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Column base" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Column base: rectangular plate with a socket boss and two bolt holes.

Frame: z up from the bottom face, boss axis on Z.
"""
from pathlib import Path
from build123d import Box, Cylinder, Pos, Align, export_step

PLATE_L = 100.0
PLATE_W = 60.0
PLATE_T = 12.0
BOSS_D = 40.0
HEIGHT = 42.0           # overall, bottom to boss top
SOCKET_D = 25.0
SOCKET_DEPTH = 35.0     # blind, from the boss top
HOLE_D = 9.0
HOLE_PITCH = 76.0


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    part = Box(PLATE_L, PLATE_W, PLATE_T, align=c) + Cylinder(BOSS_D / 2, HEIGHT, align=c)
    part -= Pos(0, 0, HEIGHT - SOCKET_DEPTH) * Cylinder(SOCKET_D / 2, SOCKET_DEPTH + 1, align=c)
    for x in (-HOLE_PITCH / 2, HOLE_PITCH / 2):
        part -= Pos(x, 0, -1) * Cylinder(HOLE_D / 2, PLATE_T + 2, align=c)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
