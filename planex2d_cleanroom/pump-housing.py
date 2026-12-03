# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Gear pump housing" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Gear pump housing: block with a figure-eight gear cavity, two blind shaft
bores, a cross port with spot faces, ten tapped-hole drillings and four
through bolt holes.

Frame: z = 0 on the bottom face, cavity open at the top; the gear centres lie
on the X axis at x = -17 and +17; the port runs along Y.
"""
import math
from pathlib import Path
from build123d import RectangleRounded, extrude, Cylinder, Pos, Rot, Align, export_step

LENGTH = 130.0
WIDTH = 90.0
HEIGHT = 30.0
CORNER_R = 10.0
BOLT_D = 9.0
BOLT_PITCH_X = 110.0
BOLT_PITCH_Y = 70.0
CENTRES = 34.0
CAVITY_D = 38.5
CAVITY_DEPTH = 20.0
SHAFT_D = 15.0
SHAFT_DEPTH = 8.0       # below the cavity floor
PORT_D = 12.0           # along Y through both side walls, on the cavity's mid-height
PORT_Z = 20.0
SPOT_D = 22.0           # spot face at each side
SPOT_DEPTH = 1.0
TAP_PATH_R = 27.25      # 10x Ø5 ↧15 EQS on the figure-eight path
TAPS = 10
TAP_D = 5.0
TAP_DEPTH = 15.0


def tap_positions():
    c = CENTRES / 2
    cusp = math.degrees(math.acos(c / TAP_PATH_R))
    per_lobe = TAPS // 2
    step = (360.0 - 2 * cusp) / per_lobe
    pts = []
    for sx in (-1, 1):
        for k in range(per_lobe):
            a = math.radians(180.0 + (k - (per_lobe - 1) / 2) * step)
            pts.append((sx * (-c + TAP_PATH_R * math.cos(a)), TAP_PATH_R * math.sin(a)))
    return pts


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    part = extrude(RectangleRounded(LENGTH, WIDTH, CORNER_R), HEIGHT)
    for sx in (-1, 1):
        for sy in (-1, 1):
            part -= Pos(sx * BOLT_PITCH_X / 2, sy * BOLT_PITCH_Y / 2, -1) * Cylinder(BOLT_D / 2, HEIGHT + 2, align=c)
    floor = HEIGHT - CAVITY_DEPTH
    for x in (-CENTRES / 2, CENTRES / 2):
        part -= Pos(x, 0, floor) * Cylinder(CAVITY_D / 2, CAVITY_DEPTH + 1, align=c)
        part -= Pos(x, 0, floor - SHAFT_DEPTH) * Cylinder(SHAFT_D / 2, SHAFT_DEPTH + 1, align=c)
    part -= Pos(0, 0, PORT_Z) * Rot(90, 0, 0) * Cylinder(PORT_D / 2, WIDTH + 2)
    for sy in (-1, 1):
        part -= Pos(0, sy * (WIDTH / 2 - SPOT_DEPTH), PORT_Z) * Rot(-sy * 90, 0, 0) * Cylinder(
            SPOT_D / 2, SPOT_DEPTH + 1, align=c)
    for x, y in tap_positions():
        part -= Pos(x, y, HEIGHT - TAP_DEPTH) * Cylinder(TAP_D / 2, TAP_DEPTH + 1, align=c)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
