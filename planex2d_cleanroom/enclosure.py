# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Electronics enclosure" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Electronics enclosure: open box with rounded corners, a lid rebate and four
screw bosses.

Frame: z up from the outside of the floor, centred in X and Y.
"""
from pathlib import Path
from build123d import RectangleRounded, extrude, Cylinder, Pos, Align, export_step

LENGTH = 100.0
WIDTH = 60.0
HEIGHT = 35.0
CORNER_R = 8.0          # outside corners
WALL = 2.5              # wall and floor
REBATE_W = 1.2          # lid rebate, inside top edge
REBATE_D = 2.0
BOSS_D = 8.0
BOSS_PITCH_X = 84.0
BOSS_PITCH_Y = 44.0
BOSS_H = 27.5           # above the floor's top face
BOSS_HOLE_D = 2.5
BOSS_HOLE_DEPTH = BOSS_H  # not dimensioned; taken as the full boss height (down to the floor)


def rr(offset, h, z0=0.0):
    """Rounded rectangle offset inward by `offset`, corner radii concentric with the outside."""
    return Pos(0, 0, z0) * extrude(
        RectangleRounded(LENGTH - 2 * offset, WIDTH - 2 * offset, CORNER_R - offset), h)


def build():
    part = rr(0, HEIGHT)
    part -= rr(WALL, HEIGHT, WALL)
    part -= rr(WALL - REBATE_W, REBATE_D + 1, HEIGHT - REBATE_D)
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = (sx * BOSS_PITCH_X / 2, sy * BOSS_PITCH_Y / 2)
            part += Pos(*p, WALL - 0.01) * Cylinder(BOSS_D / 2, BOSS_H + 0.01, align=c)
            part -= Pos(*p, WALL + BOSS_H - BOSS_HOLE_DEPTH) * Cylinder(BOSS_HOLE_D / 2, BOSS_HOLE_DEPTH + 1, align=c)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
