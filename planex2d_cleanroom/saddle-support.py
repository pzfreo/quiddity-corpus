# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Saddle support" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Saddle support: base plate with four holes and a tapered upright carrying
a semicircular saddle.

Frame: z up from the bottom face, centred in X and Y; the saddle axis runs
along Y.
"""
from pathlib import Path
from build123d import (BuildSketch, BuildLine, Polyline, make_face, extrude, Plane, Box, Cylinder,
                       Pos, Rot, Align, export_step)

BASE_L = 120.0
BASE_W = 60.0
BASE_T = 10.0
HEIGHT = 50.0           # overall
UPRIGHT_L = 80.0        # along X
UPRIGHT_W_BOTTOM = 40.0  # along Y at the base top
UPRIGHT_W_TOP = 24.0
SADDLE_R = 25.0         # centre on the top face
HOLE_D = 11.0
HOLE_PITCH_X = 100.0
HOLE_PITCH_Y = 36.0


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    part = Box(BASE_L, BASE_W, BASE_T, align=c)
    # tapered upright: trapezoid in YZ, extruded along X
    with BuildSketch(Plane.YZ) as sk:
        with BuildLine():
            Polyline((-UPRIGHT_W_BOTTOM / 2, BASE_T), (UPRIGHT_W_BOTTOM / 2, BASE_T),
                     (UPRIGHT_W_TOP / 2, HEIGHT), (-UPRIGHT_W_TOP / 2, HEIGHT), close=True)
        make_face()
    part += extrude(sk.sketch, amount=UPRIGHT_L / 2, both=True)
    part -= Pos(0, 0, HEIGHT) * Rot(90, 0, 0) * Cylinder(SADDLE_R, BASE_W + 2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            part -= Pos(sx * HOLE_PITCH_X / 2, sy * HOLE_PITCH_Y / 2, -1) * Cylinder(HOLE_D / 2, BASE_T + 2, align=c)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
