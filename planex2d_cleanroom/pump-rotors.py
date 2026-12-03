# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Gear pump rotors" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Gear pump rotors: idler and drive rotor, m2 z17 spur gears with shafts.

Tooth flanks are involutes from the base circle to the tip, continued as
radial lines down to the root circle (sharp root, as drawn), thinned by 0.025
per flank measured along the pitch circle. Involutes are B-splines through 80
exact involute points per flank.

Frame (both rotors): gear axis on Z, z = 0 on the gear's lower face, a tooth
centred on +X. In the combined file the idler sits at x = -17 and the drive
rotor at x = +17 (centre distance 34, teeth in mesh); the separate files have
each rotor on the origin. The drive rotor's keyseat faces -Y.
"""
import math
from pathlib import Path
from build123d import (Wire, Edge, Face, Vector, Cylinder, Box, SlotOverall, Pos, Rot, Align, Plane,
                       extrude, Compound, export_step)

M = 2.0
Z = 17
ALPHA = 20.0
X_SHIFT = 0.0
THIN = 0.025            # flank thinning, along the pitch circle, each flank
TIP_D = 38.0
ROOT_D = 29.0           # standard 1.25 m dedendum; matches the drawn root circle
FACE_W = 20.0
SHAFT_D = 15.0
IDLER_UP, IDLER_DOWN = 9.0, 7.0      # shaft stubs above / below the gear
DRIVE_UP, DRIVE_DOWN = 50.0, 7.0
KEY_W, KEY_DEPTH, KEY_L = 5.0, 3.0, 20.0
KEY_FROM_END = 5.0      # keyseat starts 5 below the drive shaft's top end
CENTRES = 34.0
INV_POINTS = 80


def inv(a):
    return math.tan(a) - a


def polar(r, ang):
    return Vector(r * math.cos(ang), r * math.sin(ang), 0)


def space_face():
    """One tooth space, centred on +X."""
    a = math.radians(ALPHA)
    r = M * Z / 2
    rb = r * math.cos(a)
    ra, rf = TIP_D / 2, ROOT_D / 2
    half_tooth_pitch = (math.pi / 2 + 2 * X_SHIFT * math.tan(a)) / Z - THIN / r
    half_base = half_tooth_pitch + inv(a)
    beta = -(math.pi / Z - half_base)   # base angle of the lower flank

    def flank(sign):
        pts = []
        for i in range(INV_POINTS + 1):
            rr = rb + (ra + 0.02 - rb) * (i / INV_POINTS) ** 1.5
            pts.append(polar(rr, sign * (beta - inv(math.acos(min(1.0, rb / rr))))))
        return pts

    lo, hi = flank(1), flank(-1)
    root_lo, root_hi = polar(rf, beta), polar(rf, -beta)
    out_lo = polar(ra + 1, math.atan2(lo[-1].Y, lo[-1].X))
    out_hi = polar(ra + 1, math.atan2(hi[-1].Y, hi[-1].X))
    edges = [
        Edge.make_spline(list(reversed(lo))),
        Edge.make_line(lo[0], root_lo),
        Edge.make_three_point_arc(root_lo, polar(rf, 0), root_hi),
        Edge.make_line(root_hi, hi[0]),
        Edge.make_spline(hi),
        Edge.make_line(hi[-1], out_hi),
        Edge.make_line(out_hi, out_lo),
        Edge.make_line(out_lo, lo[-1]),
    ]
    return Face(Wire(edges))


def gear():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    g = Cylinder(TIP_D / 2, FACE_W, align=c)
    sp = Pos(0, 0, -1) * extrude(space_face(), FACE_W + 2, dir=(0, 0, 1))
    pitch = 360.0 / Z
    for i in range(Z):
        g -= Rot(0, 0, pitch / 2 + i * pitch) * sp   # tooth centred on +X
    return g


def rotor(up, down):
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    return gear() + Pos(0, 0, -down) * Cylinder(SHAFT_D / 2, down + FACE_W + up, align=c)


def idler():
    return rotor(IDLER_UP, IDLER_DOWN)


def drive():
    part = rotor(DRIVE_UP, DRIVE_DOWN)
    top = FACE_W + DRIVE_UP
    zc = top - KEY_FROM_END - KEY_L / 2
    # keyseat: rounded slot in the XZ plane on the -Y side, KEY_DEPTH deep from the shaft surface
    slot = Plane.XZ * SlotOverall(KEY_L, KEY_W, rotation=90)
    key = Pos(0, -SHAFT_D / 2 + KEY_DEPTH, zc) * extrude(slot, amount=KEY_DEPTH + 5)  # Plane.XZ normal is -Y
    return part - key


def span_over_teeth(k=3):
    a = math.radians(ALPHA)
    w = M * math.cos(a) * ((k - 0.5) * math.pi + Z * inv(a)) + 2 * X_SHIFT * M * math.sin(a)
    return w - 2 * THIN * math.cos(a)


if __name__ == "__main__":
    here = Path(__file__).parent
    i, d = idler(), drive()
    print(f"W3 = {span_over_teeth():.6f}; idler {i.volume:.1f}; drive {d.volume:.1f}")
    export_step(i, str(here / "pump-rotors-idler.step"))
    export_step(d, str(here / "pump-rotors-drive.step"))
    both = Compound([Pos(-CENTRES / 2, 0, 0) * i, Pos(CENTRES / 2, 0, 0) * d])
    export_step(both, str(here / "pump-rotors.step"))
    print("wrote", here / "pump-rotors.step")
