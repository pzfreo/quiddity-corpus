# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Square-to-round transition" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Square-to-round transition: square bottom flange, round top flange, joined
by a 3 mm ruled transition (each side of the square ruled to a quarter of the
circle, the square's corners meeting the circle at 45 degrees).

Frame: axis on Z, z = 0 on the underside of the square flange.
"""
import math
from pathlib import Path
from build123d import (Wire, Edge, Solid, Box, Cylinder, Pos, Align, Vector, export_step)

HEIGHT = 120.0
FLANGE_T = 6.0                 # both flanges
SQ_FLANGE = 140.0
SQ_HOLE_PITCH = 120.0
RD_FLANGE_D = 120.0
RD_HOLE_PCD = 100.0            # 4 holes at 45 degrees
HOLE_D = 9.0
SQ_OUT = 100.0                 # transition outside at the bottom (square)
RD_OUT = 80.0                  # transition outside at the top (round)
WALL = 3.0                     # "3 all around"


def square_wire(side, z):
    h = side / 2
    pts = [Vector(h, h, z), Vector(-h, h, z), Vector(-h, -h, z), Vector(h, -h, z)]
    return Wire([Edge.make_line(pts[i], pts[(i + 1) % 4]) for i in range(4)])


def circle_wire(d, z):
    r = d / 2
    edges = []
    for i in range(4):
        a0 = math.radians(45 + 90 * i)
        am = a0 + math.radians(45)
        a1 = a0 + math.radians(90)
        p = lambda a: Vector(r * math.cos(a), r * math.sin(a), z)
        edges.append(Edge.make_three_point_arc(p(a0), p(am), p(a1)))
    return Wire(edges)


def ruled(sq, rd, z0, z1):
    return Solid.make_loft([square_wire(sq, z0), circle_wire(rd, z1)], ruled=True)


def build():
    z0, z1 = FLANGE_T, HEIGHT - FLANGE_T
    shell = ruled(SQ_OUT, RD_OUT, z0, z1) - ruled(SQ_OUT - 2 * WALL, RD_OUT - 2 * WALL, z0 - 1e-3, z1 + 1e-3)
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    bottom = Box(SQ_FLANGE, SQ_FLANGE, FLANGE_T, align=c) - Pos(0, 0, -1) * Box(
        SQ_OUT - 2 * WALL, SQ_OUT - 2 * WALL, FLANGE_T + 2, align=c)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bottom -= Pos(sx * SQ_HOLE_PITCH / 2, sy * SQ_HOLE_PITCH / 2, -1) * Cylinder(HOLE_D / 2, FLANGE_T + 2, align=c)
    top = Pos(0, 0, z1) * (Cylinder(RD_FLANGE_D / 2, FLANGE_T, align=c) - Pos(0, 0, -1) * Cylinder(
        RD_OUT / 2 - WALL, FLANGE_T + 2, align=c))
    for i in range(4):
        a = math.radians(45 + 90 * i)
        top -= Pos(RD_HOLE_PCD / 2 * math.cos(a), RD_HOLE_PCD / 2 * math.sin(a), z1 - 1) * Cylinder(
            HOLE_D / 2, FLANGE_T + 2, align=c)
    return bottom + shell + top


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
