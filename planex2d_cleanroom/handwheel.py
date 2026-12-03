# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Handwheel" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Handwheel: rim, hub and five rectangular spokes.

Frame: Z is the wheel axis, z = 0 is the rim's middle plane, +Z towards the
longer (14 mm) side of the hub; one spoke points along +Y.
"""
from pathlib import Path
from build123d import Box, Cylinder, Pos, Rot, Align, export_step

RIM_OD = 140.0
RIM_ID = 124.0
RIM_T = 12.0          # rim thickness, symmetric about the middle plane
HUB_D = 40.0
BORE_D = 16.0
HUB_ABOVE = 14.0      # hub face above the middle plane
HUB_BELOW = 10.0      # hub face below the middle plane
SPOKES = 5
SPOKE_W = 12.0        # width in plan
SPOKE_T = 8.0         # thickness along the axis, symmetric about the middle plane
SPOKE_PITCH = 360.0 / SPOKES  # 72 deg, first spoke on +Y


def build():
    rim = Cylinder(RIM_OD / 2, RIM_T) - Cylinder(RIM_ID / 2, RIM_T)
    hub_len = HUB_ABOVE + HUB_BELOW
    hub = Pos(0, 0, (HUB_ABOVE - HUB_BELOW) / 2) * Cylinder(HUB_D / 2, hub_len)
    part = rim + hub
    spoke_len = (RIM_ID + RIM_OD) / 4  # from the axis to the middle of the rim
    for i in range(SPOKES):
        spoke = Rot(0, 0, 90 + i * SPOKE_PITCH) * Box(
            spoke_len, SPOKE_W, SPOKE_T, align=(Align.MIN, Align.CENTER, Align.CENTER))
        part = part + spoke
    part = part - Cylinder(BORE_D / 2, 100)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
