# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Manifold block" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Manifold block: three Ø8 drillings meeting at one junction, each port with
a Ø14 spot-face counterbore, plus two Ø6.6 mounting holes.

Frame: x from the left face, y back from the front face, z up from the bottom.
"""
from pathlib import Path
from build123d import Box, Cylinder, Pos, Rot, Align, export_step

LENGTH = 70.0           # X
DEPTH = 50.0            # Y
HEIGHT = 40.0           # Z
JX, JY, JZ = 15.0, 30.0, 20.0   # junction of the three drillings
BORE_D = 8.0
PORT_D = 14.0           # counterbore at each port
PORT_DEPTH = 2.0
MOUNT_D = 6.6
MOUNT_X = 50.0
MOUNT_Y = (10.0, 42.0)


def drill(axis, start, length, d):
    """Cylinder of diameter d from `start` along axis ('+x', '-y', '-z'...) for `length`."""
    rot = {'+x': Rot(0, 90, 0), '-x': Rot(0, -90, 0), '+y': Rot(-90, 0, 0),
           '-y': Rot(90, 0, 0), '+z': Rot(0, 0, 0), '-z': Rot(180, 0, 0)}[axis]
    return Pos(*start) * rot * Cylinder(d / 2, length, align=(Align.CENTER, Align.CENTER, Align.MIN))


def build():
    r = BORE_D / 2
    part = Box(LENGTH, DEPTH, HEIGHT, align=(Align.MIN, Align.MIN, Align.MIN))
    # each drilling runs from its port to the far side of the crossing drilling (flat end)
    # front port, along +Y to y = JY + r
    part -= drill('+y', (JX, -1, JZ), JY + r + 1, BORE_D)
    part -= drill('+y', (JX, -1, JZ), PORT_DEPTH + 1, PORT_D)
    # right port, along -X to x = JX - r
    part -= drill('-x', (LENGTH + 1, JY, JZ), LENGTH + 1 - (JX - r), BORE_D)
    part -= drill('-x', (LENGTH + 1, JY, JZ), PORT_DEPTH + 1, PORT_D)
    # top port, along -Z to z = JZ - r
    part -= drill('-z', (JX, JY, HEIGHT + 1), HEIGHT + 1 - (JZ - r), BORE_D)
    part -= drill('-z', (JX, JY, HEIGHT + 1), PORT_DEPTH + 1, PORT_D)
    for y in MOUNT_Y:
        part -= drill('+z', (MOUNT_X, y, -1), HEIGHT + 2, MOUNT_D)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
