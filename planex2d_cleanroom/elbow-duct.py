# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Elbow duct" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Elbow duct: 60 x 40 rectangular duct (R8 outside corners, 2 mm wall) with a
50 mm straight, a 90 degree R80 bend and a 40 mm straight, and a flange at
each end.

Frame: bend in the XZ plane; z = 0 on the underside of the bottom flange; the
vertical duct axis is the Z axis; the horizontal leg runs along +X.
"""
import math
from pathlib import Path
from build123d import (RectangleRounded, Plane, Axis, extrude, revolve, Box, Cylinder, Pos, Rot,
                       Align, export_step)

DUCT_W = 60.0           # in the bend plane
DUCT_D = 40.0           # across the bend plane
CORNER_R = 8.0          # outside
WALL = 2.0
BEND_R = 80.0           # centre line
LEG1 = 50.0             # vertical straight, from the bottom flange's top face
LEG2 = 40.0             # horizontal straight, from the end of the bend to the end flange's inner face
FLANGE_T = 6.0
FLANGE_L = 90.0         # along the bend plane
FLANGE_W = 70.0         # across
HOLE_D = 7.0
HOLE_PITCH_L = 76.0
HOLE_PITCH_W = 56.0


def duct(w, d, r, z_start, x_end):
    """Solid duct of a rounded-rectangle section along the centre line."""
    z_bend = FLANGE_T + LEG1
    sec = RectangleRounded(w, d, r)
    leg1 = Pos(0, 0, z_start) * extrude(sec, z_bend - z_start)
    bend_sec = Plane.XY.offset(z_bend) * sec
    bend = revolve(bend_sec, axis=Axis((BEND_R, 0, z_bend), (0, 1, 0)), revolution_arc=90)
    leg2 = Pos(BEND_R, 0, z_bend + BEND_R) * Rot(0, 90, 0) * extrude(sec, x_end - BEND_R)
    return leg1 + bend + leg2


def build():
    z_bend = FLANGE_T + LEG1
    x_flange = BEND_R + LEG2
    z_axis2 = z_bend + BEND_R
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    outer = duct(DUCT_W, DUCT_D, CORNER_R, 0.0, x_flange)
    bottom = Box(FLANGE_L, FLANGE_W, FLANGE_T, align=c)
    end = Pos(x_flange, 0, z_axis2) * Rot(0, 90, 0) * Box(FLANGE_L, FLANGE_W, FLANGE_T, align=c)
    part = outer + bottom + end
    part -= duct(DUCT_W - 2 * WALL, DUCT_D - 2 * WALL, CORNER_R - WALL, -1.0, x_flange + FLANGE_T + 1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            part -= Pos(sx * HOLE_PITCH_L / 2, sy * HOLE_PITCH_W / 2, -1) * Cylinder(HOLE_D / 2, FLANGE_T + 2, align=c)
            part -= Pos(x_flange - 1, sy * HOLE_PITCH_W / 2, z_axis2 + sx * HOLE_PITCH_L / 2) * Rot(0, 90, 0) * Cylinder(
                HOLE_D / 2, FLANGE_T + 2, align=c)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
