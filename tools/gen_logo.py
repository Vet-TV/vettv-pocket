# SPDX-License-Identifier: GPL-3.0-or-later

# /// script
# requires-python = ">=3.11"
# ///
"""Writes the VetTV Pocket emblem (by VetTV Studios) — a crimson rounded studio-pocket
badge with a crisp white geometric 'V' monogram and live broadcast dot — in all forms used
across the app and repository:

  app/res/drawable/ic_launcher_foreground.xml   adaptive launcher icon foreground
  app/res/drawable/ic_launcher_monochrome.xml   single-colour themed icon (monogram as holes)
  assets/vettv-pocket-logo.svg                  static logo for README and iOS Assistant icon
  assets/vettv-pocket-boot.svg                  animated boot emblem (SMIL, no script)

The geometry and timing match app/src/com/vettvstudios/pocket/BootAnimation.java.

usage: python3 tools/gen_logo.py
"""
import math
import os

CRIMSON = "#E53935"
WHITE = "#F5F5F7"
BG = "#0E1116"

# Badge and monogram geometry (origin at badge center; matches BootAnimation.java).
HALF_W, HALF_H, CORNER = 92, 82, 36
BAR_HALF_W, BAR_TOP, BAR_BOTTOM, BAR_R = 36, -100, -90, 5
DOT_X, DOT_Y, DOT_R = 0, -40, 10.5

# Adaptive icon canvas (108x108 dp; safe zone is middle 72x72 dp).
UNIT = 0.25
MIDDLE_Y = -9.0  # midpoint between BAR_TOP (-100) and HALF_H (82)

# Web SVG canvas.
FRAME, FRAME_CORNER = 400, 56
REST_Y = 9.0
CREDIT = "VetTV Pocket logo and boot emblem by VetTV Studios (original artwork for the VetTV Pocket fork of iDroid)."


def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def round_rect(x0, y0, x1, y1, r):
    return (
        f"M{n(x0 + r)},{n(y0)}"
        f"L{n(x1 - r)},{n(y0)}"
        f"A{n(r)},{n(r)} 0 0 1 {n(x1)},{n(y0 + r)}"
        f"L{n(x1)},{n(y1 - r)}"
        f"A{n(r)},{n(r)} 0 0 1 {n(x1 - r)},{n(y1)}"
        f"L{n(x0 + r)},{n(y1)}"
        f"A{n(r)},{n(r)} 0 0 1 {n(x0)},{n(y1 - r)}"
        f"L{n(x0)},{n(y0 + r)}"
        f"A{n(r)},{n(r)} 0 0 1 {n(x0 + r)},{n(y0)}Z"
    )


def circle(x, y, r):
    return (
        f"M{n(x - r)},{n(y)}"
        f"A{n(r)},{n(r)} 0 1 0 {n(x + r)},{n(y)}"
        f"A{n(r)},{n(r)} 0 1 0 {n(x - r)},{n(y)}Z"
    )


BADGE = round_rect(-HALF_W, -HALF_H, HALF_W, HALF_H, CORNER)
TOP_BAR = round_rect(-BAR_HALF_W, BAR_TOP, BAR_HALF_W, BAR_BOTTOM, BAR_R)
# Bold geometric VetTV 'V' monogram.
V_MONOGRAM = "M-52,-36L-27,-36L0,18L27,-36L52,-36L11,48L-11,48Z"
DOT = circle(DOT_X, DOT_Y, DOT_R)


def fill_xml(colour, data, even_odd=False):
    rule = ' android:fillType="evenOdd"' if even_odd else ""
    return f'<path android:fillColor="{colour}"{rule} android:pathData="{data}" />'


def drawable(what, lines):
    body = "\n".join("        " + line for line in lines)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<!-- Written by tools/gen_logo.py: VetTV Pocket emblem ({what}). -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <group
        android:translateX="54"
        android:translateY="{n(54 - MIDDLE_Y * UNIT)}"
        android:scaleX="{UNIT}"
        android:scaleY="{UNIT}">
{body}
    </group>
</vector>
"""


def svg(label, body):
    half = FRAME // 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-half} {-half} {FRAME} {FRAME}" width="{FRAME}" height="{FRAME}" role="img" aria-label="{label}">
<!-- Written by tools/gen_logo.py. -->
<title>{label}</title>
<desc>{CREDIT}</desc>
<rect x="{-half}" y="{-half}" width="{FRAME}" height="{FRAME}" rx="{FRAME_CORNER}" fill="{BG}"/>
{body}
</svg>
"""


def logo_svg():
    # Keep crimson (#E53935) and white (#F5F5F7) paths on separate lines so
    # scripts/build-installer.sh can split them into AppIcon layers cleanly.
    return svg(
        "VetTV Pocket by VetTV Studios",
        f"""<g transform="translate(0 {n(REST_Y)})">
<path fill="{CRIMSON}" d="{BADGE + TOP_BAR}"/>
<path fill="{WHITE}" d="{V_MONOGRAM + DOT}"/>
</g>""",
    )


def boot_svg():
    # Animated SMIL preview matching BootAnimation.java (2.6s intro + smooth pulse).
    return svg(
        "VetTV Pocket boot animation",
        f"""<g transform="translate(0 {n(REST_Y)})">
<g opacity="1">
  <animate attributeName="opacity" dur="5.6s" repeatCount="indefinite" keyTimes="0;0.1;0.9;1" values="0;1;1;0"/>
  <g>
    <animateTransform attributeName="transform" type="scale" dur="5.6s" repeatCount="indefinite" keyTimes="0;0.11;0.15;1" values="0.82;1.03;1;1"/>
    <path fill="{CRIMSON}" d="{BADGE}"/>
  </g>
  <g>
    <animate attributeName="opacity" dur="5.6s" repeatCount="indefinite" keyTimes="0;0.08;0.17;1" values="0;0;1;1"/>
    <animateTransform attributeName="transform" type="translate" dur="5.6s" repeatCount="indefinite" keyTimes="0;0.08;0.17;1" values="0 -16;0 -16;0 0;0 0"/>
    <path fill="{CRIMSON}" d="{TOP_BAR}"/>
  </g>
  <g>
    <animate attributeName="opacity" dur="5.6s" repeatCount="indefinite" keyTimes="0;0.14;0.24;1" values="0;0;1;1"/>
    <animateTransform attributeName="transform" type="scale" dur="5.6s" repeatCount="indefinite" keyTimes="0;0.14;0.23;0.27;1" values="0.65;0.65;1.04;1;1"/>
    <path fill="{WHITE}" d="{V_MONOGRAM}"/>
  </g>
  <g>
    <animate attributeName="opacity" dur="5.6s" repeatCount="indefinite" keyTimes="0;0.24;0.33;0.55;0.75;0.95;1" values="0;0;1;0.55;1;0.55;1"/>
    <path fill="{WHITE}" d="{DOT}"/>
  </g>
</g>
</g>""",
    )


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.join(root, "app/res/drawable")
    assets = os.path.join(root, "assets")
    os.makedirs(assets, exist_ok=True)
    with open(os.path.join(assets, "vettv-pocket-logo.svg"), "w", encoding="utf-8") as f:
        f.write(logo_svg())
    with open(os.path.join(assets, "vettv-pocket-boot.svg"), "w", encoding="utf-8") as f:
        f.write(boot_svg())
    with open(f"{out}/ic_launcher_foreground.xml", "w", encoding="utf-8") as f:
        f.write(drawable("in its colours", [
            fill_xml(CRIMSON, BADGE + TOP_BAR),
            fill_xml(WHITE, V_MONOGRAM + DOT),
        ]))
    with open(f"{out}/ic_launcher_monochrome.xml", "w", encoding="utf-8") as f:
        f.write(drawable("in one colour", [
            fill_xml(WHITE, TOP_BAR),
            fill_xml(WHITE, BADGE + V_MONOGRAM + DOT, True),
        ]))


if __name__ == "__main__":
    main()
