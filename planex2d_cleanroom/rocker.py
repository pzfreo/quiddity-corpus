# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Rocker" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Rocker: bell-crank with 30 mm main and upper bosses, a 20 mm thick web/arms, and a
forked right-hand end.

Frame: main bore axis is Z, its centre at the origin; the plan profile lies in
XY (+X towards the forked end, +Y towards the upper boss); z = 0 is the middle
plane.
"""
import math
from pathlib import Path
from build123d import (BuildSketch, BuildLine, Line, CenterArc, ThreePointArc, make_face,
                       extrude, Cylinder, Box, Pos, Align, Plane, export_step)

# Main boss
MAIN_R = 22.0
MAIN_BORE_D = 26.0
MAIN_T = 30.0
# Upper boss (centre 5 left of and 70 above the main bore)
UP_X, UP_Y = -5.0, 70.0
UP_R = 14.0
UP_HOLE_D = 10.0
UP_T = 30.0              # upper boss is as thick as the main boss (top view hidden edges at x=-19 and 9 run to +/-15)
# Forked end (centre 85 right of and 10 below the main bore)
END_X, END_Y = 85.0, -10.0
END_R = 11.0
END_HOLE_D = 8.0
# Web / arms
ARM_T = 20.0
FILLET_C = (28.0, 32.0)   # centre of the R10 fillet
FILLET_R = 10.0
UPPER_ARC_R = 110.0       # R110: tangent to the R10 fillet and the R11 end
LOWER_ARC_R = 50.0        # R50: tangent to the R22 boss and the R11 end
# Fork
SLOT_W = 8.0
SLOT_START_R = 60.0       # slot bottom is the R60 arc about the main bore


def circle_from_two(c1, d1, c2, d2, pick):
    """Point at distance d1 from c1 and d2 from c2; pick chooses the solution."""
    x1, y1 = c1; x2, y2 = c2
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    a = (d1 * d1 - d2 * d2 + d * d) / (2 * d)
    h = math.sqrt(d1 * d1 - a * a)
    mx, my = x1 + a * dx / d, y1 + a * dy / d
    sols = [(mx + h * dy / d, my - h * dx / d), (mx - h * dy / d, my + h * dx / d)]
    return pick(sols)


def toward(c, p, r):
    """Point at radius r from c in the direction of p."""
    d = math.hypot(p[0] - c[0], p[1] - c[1])
    return (c[0] + r * (p[0] - c[0]) / d, c[1] + r * (p[1] - c[1]) / d)


def away(c, p, r):
    d = math.hypot(p[0] - c[0], p[1] - c[1])
    return (c[0] - r * (p[0] - c[0]) / d, c[1] - r * (p[1] - c[1]) / d)


def ext_tangent(c1, r1, c2, r2, side):
    """Outer tangent line between two circles; side=+1 left of c1->c2, -1 right."""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    # normal n with n.(c2-c1) = r1 - r2
    cos_t = (r1 - r2) / d
    sin_t = math.sqrt(1 - cos_t * cos_t)
    nx = ux * cos_t - side * uy * sin_t
    ny = uy * cos_t + side * ux * sin_t
    return (c1[0] + r1 * nx, c1[1] + r1 * ny), (c2[0] + r2 * nx, c2[1] + r2 * ny)


def mid_on_arc(c, r, p, q, ccw=True):
    a0 = math.atan2(p[1] - c[1], p[0] - c[0])
    a1 = math.atan2(q[1] - c[1], q[0] - c[0])
    if ccw:
        while a1 <= a0: a1 += 2 * math.pi
    else:
        while a1 >= a0: a1 -= 2 * math.pi
    am = (a0 + a1) / 2
    return (c[0] + r * math.cos(am), c[1] + r * math.sin(am))


def profile_points():
    O = (0.0, 0.0); U = (UP_X, UP_Y); E = (END_X, END_Y); F = FILLET_C
    # R50 centre: externally tangent to the R22 boss and the R11 end, below them
    c50 = circle_from_two(O, MAIN_R + LOWER_ARC_R, E, END_R + LOWER_ARC_R, lambda s: min(s, key=lambda p: p[1]))
    # R110 centre: externally tangent to the R10 fillet, enclosing the R11 end, below
    c110 = circle_from_two(F, FILLET_R + UPPER_ARC_R, E, UPPER_ARC_R - END_R, lambda s: min(s, key=lambda p: p[1]))
    t_main_50 = toward(O, c50, MAIN_R)
    t_50_end = toward(E, c50, END_R)
    t_end_110 = toward(c110, E, UPPER_ARC_R)  # internal tangency: on the ray c110 -> E
    t_110_f = toward(c110, F, UPPER_ARC_R)
    # right line: tangent from the R10 fillet (line on its far side) to the R14 boss
    # The fillet is concave: the line is a "crossed" tangent between the fillet
    # circle and the boss circle. Solve numerically.
    t_f_line, t_line_up = cross_tangent(F, FILLET_R, U, UP_R)
    # left line: outer tangent between R14 boss and R22 boss, on the left
    t_up_left, t_main_left = ext_tangent(U, UP_R, O, MAIN_R, side=-1)
    return dict(c50=c50, c110=c110, t_main_50=t_main_50, t_50_end=t_50_end, t_end_110=t_end_110,
                t_110_f=t_110_f, t_f_line=t_f_line, t_line_up=t_line_up, t_up_left=t_up_left,
                t_main_left=t_main_left)


def cross_tangent(c1, r1, c2, r2):
    """Internal (crossing) tangent from circle 1 (fillet, material outside) to circle 2.

    Choose the solution whose line passes to the left (-X side) of the fillet
    centre and to the right (+X side) of the boss centre.
    """
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    d = math.hypot(dx, dy)
    best = None
    for side in (1, -1):
        cos_t = (r1 + r2) / d
        sin_t = math.sqrt(1 - cos_t * cos_t)
        ux, uy = dx / d, dy / d
        nx = ux * cos_t - side * uy * sin_t
        ny = uy * cos_t + side * ux * sin_t
        p1 = (c1[0] + r1 * nx, c1[1] + r1 * ny)
        p2 = (c2[0] - r2 * nx, c2[1] - r2 * ny)
        if p1[0] < c1[0] and p2[0] > c2[0]:
            best = (p1, p2)
    return best


def build():
    P = profile_points()
    O = (0.0, 0.0); U = (UP_X, UP_Y); E = (END_X, END_Y); F = FILLET_C
    with BuildSketch() as sk:
        with BuildLine():
            # R22 boss, CCW from the left tangent round the bottom to the R50 tangent
            ThreePointArc(P["t_main_left"], mid_on_arc(O, MAIN_R, P["t_main_left"], P["t_main_50"]), P["t_main_50"])
            # R50 (concave), clockwise about its own centre
            ThreePointArc(P["t_main_50"], mid_on_arc(P["c50"], LOWER_ARC_R, P["t_main_50"], P["t_50_end"], ccw=False), P["t_50_end"])
            # R11 end, CCW
            ThreePointArc(P["t_50_end"], mid_on_arc(E, END_R, P["t_50_end"], P["t_end_110"]), P["t_end_110"])
            # R110, CCW about its centre
            ThreePointArc(P["t_end_110"], mid_on_arc(P["c110"], UPPER_ARC_R, P["t_end_110"], P["t_110_f"]), P["t_110_f"])
            # R10 fillet (concave), clockwise about its centre
            ThreePointArc(P["t_110_f"], mid_on_arc(F, FILLET_R, P["t_110_f"], P["t_f_line"], ccw=False), P["t_f_line"])
            Line(P["t_f_line"], P["t_line_up"])
            # R14 upper boss, CCW over the top
            ThreePointArc(P["t_line_up"], mid_on_arc(U, UP_R, P["t_line_up"], P["t_up_left"]), P["t_up_left"])
            Line(P["t_up_left"], P["t_main_left"])
        make_face()
    web = extrude(sk.sketch, amount=ARM_T / 2, both=True)
    part = web + Cylinder(MAIN_R, MAIN_T) + Pos(UP_X, UP_Y) * Cylinder(UP_R, UP_T)
    # Fork slot: 8 wide, centred on the middle plane, outside R60 about the main bore
    slot = Box(200, 200, SLOT_W, align=(Align.MIN, Align.CENTER, Align.CENTER)) - Cylinder(SLOT_START_R, SLOT_W)
    slot = slot & Pos(END_X / 2, END_Y, 0) * Box(200, 60, SLOT_W)  # keep only the right-hand arm region
    part = part - slot
    part = part - Cylinder(MAIN_BORE_D / 2, 100)
    part = part - Pos(UP_X, UP_Y) * Cylinder(UP_HOLE_D / 2, 100)
    part = part - Pos(END_X, END_Y) * Cylinder(END_HOLE_D / 2, 100)
    return part, P


if __name__ == "__main__":
    part, P = build()
    for k, v in P.items():
        print(f"{k:12s} ({v[0]:8.3f}, {v[1]:8.3f})")
    out = Path(__file__).with_suffix(".step")
    export_step(part, str(out))
    print("wrote", out)
