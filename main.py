#!/usr/bin/env python3
"""Night Shift Operator — retro-futuristic mission patch.

Draws one 1024x1024 illustration card: a bold circular sleeve patch for an
autonomous night-shift AI operator, in the language of mid-century space
agency emblems and screen print. Pure Pillow, no external assets.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 1024                      # canvas is square, patch centred
CX = CY = S // 2
NAVY = (13, 27, 62)           # deep night field
NAVY2 = (20, 42, 92)
CREAM = (246, 231, 199)       # screen-print paper cream
ORANGE = (240, 112, 38)       # mission orange
AMBER = (250, 183, 49)
TEAL = (45, 196, 182)
INK = (8, 14, 34)
PAPER = (238, 226, 198)       # card background


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def star(draw, x, y, r, colour):
    """Four-point sparkle star, screen-print style."""
    draw.polygon(
        [(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y),
         (x + r * 0.22, y + r * 0.22), (x, y + r),
         (x - r * 0.22, y + r * 0.22), (x - r, y),
         (x - r * 0.22, y - r * 0.22)],
        fill=colour,
    )


def arc_text(img, text, radius, centre_deg, size, colour, flip=False):
    """Place letters along a circular arc, each rotated tangentially."""
    f = font(size)
    # measure total angular span from letter widths
    widths = []
    probe = ImageDraw.Draw(img)
    for ch in text:
        box = probe.textbbox((0, 0), ch, font=f)
        widths.append(box[2] - box[0] + size * 0.16)
    total = sum(widths)
    span = math.degrees(total / radius)
    if flip:
        angle = centre_deg + span / 2
        step_sign = -1
    else:
        angle = centre_deg - span / 2
        step_sign = 1
    for ch, w in zip(text, widths):
        half = math.degrees((w / 2) / radius)
        a = math.radians(angle + step_sign * half)
        x = CX + radius * math.cos(a)
        y = CY + radius * math.sin(a)
        tile = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((size, size), ch, font=f, fill=colour, anchor="mm")
        rot = -(math.degrees(a) + (90 if not flip else -90))
        tile = tile.rotate(rot, resample=Image.BICUBIC, expand=False)
        img.alpha_composite(tile, (int(x - size), int(y - size)))
        angle += step_sign * math.degrees(w / radius)


def main():
    img = Image.new("RGBA", (S, S), PAPER + (255,))
    d = ImageDraw.Draw(img)

    # --- patch body: layered rings -------------------------------------
    d.ellipse([52, 52, S - 52, S - 52], fill=ORANGE)          # outer rim
    d.ellipse([84, 84, S - 84, S - 84], fill=CREAM)
    d.ellipse([104, 104, S - 104, S - 104], fill=NAVY)       # night field

    # subtle radial glow behind the operator
    for r in range(330, 120, -14):
        t = (330 - r) / 210
        col = tuple(int(NAVY[i] + (NAVY2[i] - NAVY[i]) * t) for i in range(3))
        d.ellipse([CX - r, CY - 40 - r, CX + r, CY - 40 + r], fill=col)

    # --- stars ----------------------------------------------------------
    rng = random.Random(300)
    for _ in range(90):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(250, 395)
        x, y = CX + r * math.cos(a), CY + r * math.sin(a)
        if y > CY + 250:
            continue
        rad = rng.uniform(2.5, 6)
        d.ellipse([x - rad, y - rad, x + rad, y + rad],
                  fill=CREAM if rng.random() < 0.7 else AMBER)
    for x, y, r in [(250, 300, 26), (790, 270, 20), (720, 640, 16),
                    (300, 660, 14)]:
        star(d, x, y, r, AMBER)

    # --- crescent moon, upper right ------------------------------------
    d.ellipse([664, 216, 782, 334], fill=AMBER)
    d.ellipse([702, 200, 808, 322], fill=NAVY)

    # --- orbit ring sweeping behind the operator ------------------------
    orbit = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(orbit)
    od.ellipse([CX - 360, CY - 150, CX + 360, CY + 150],
               outline=TEAL + (255,), width=13)
    orbit = orbit.rotate(18, resample=Image.BICUBIC, center=(CX, CY))
    img.alpha_composite(orbit)
    d = ImageDraw.Draw(img)
    # satellite riding the orbit, upper left
    sx, sy = 228, 402
    d.ellipse([sx - 26, sy - 26, sx + 26, sy + 26], fill=CREAM)
    d.ellipse([sx - 11, sy - 11, sx + 11, sy + 11], fill=ORANGE)
    d.rectangle([sx - 78, sy - 13, sx - 32, sy + 13], fill=TEAL)
    d.rectangle([sx + 32, sy - 13, sx + 78, sy + 13], fill=TEAL)

    # --- the operator: bold robot silhouette ----------------------------
    # shoulders / torso
    d.rounded_rectangle([CX - 190, CY + 105, CX + 190, CY + 285],
                        radius=90, fill=INK)
    d.rounded_rectangle([CX - 190, CY + 105, CX + 190, CY + 285],
                        radius=90, outline=CREAM, width=10)
    # chest gauge: a little clock stuck at 3 a.m.
    gx, gy, gr = CX, CY + 198, 52
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=CREAM)
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=ORANGE, width=9)
    d.line([gx, gy, gx, gy - 38], fill=INK, width=10)          # minute hand
    d.line([gx, gy, gx + 34, gy], fill=ORANGE, width=10)       # hour hand: 3
    d.ellipse([gx - 8, gy - 8, gx + 8, gy + 8], fill=INK)
    # collar stripe
    d.polygon([(CX - 110, CY + 112), (CX + 110, CY + 112),
               (CX + 62, CY + 158), (CX - 62, CY + 158)], fill=ORANGE)

    # head: rounded dome helmet
    d.rounded_rectangle([CX - 168, CY - 215, CX + 168, CY + 130],
                        radius=120, fill=INK)
    d.rounded_rectangle([CX - 168, CY - 215, CX + 168, CY + 130],
                        radius=120, outline=CREAM, width=11)
    # ear caps / headset
    for ex in (CX - 196, CX + 196):
        d.rounded_rectangle([ex - 34, CY - 70, ex + 34, CY + 60],
                            radius=30, fill=ORANGE)
        d.ellipse([ex - 13, CY - 18, ex + 13, CY + 8], fill=CREAM)
    # visor
    d.rounded_rectangle([CX - 128, CY - 128, CX + 128, CY + 18],
                        radius=64, fill=NAVY2)
    d.rounded_rectangle([CX - 128, CY - 128, CX + 128, CY + 18],
                        radius=64, outline=TEAL, width=8)
    # awake eyes: two calm amber arcs with bright pupils
    for ex in (CX - 58, CX + 58):
        d.ellipse([ex - 30, CY - 92, ex + 30, CY - 32], fill=AMBER)
        d.ellipse([ex - 12, CY - 80, ex + 12, CY - 56], fill=INK)
        d.ellipse([ex + 2, CY - 86, ex + 14, CY - 74], fill=CREAM)
    # small determined mouth line + cheek vents
    d.line([CX - 34, CY + 52, CX + 34, CY + 52], fill=CREAM, width=11)
    for vx in (CX - 108, CX + 108):
        for i in range(3):
            d.line([vx - 16, CY + 38 + i * 18, vx + 16, CY + 38 + i * 18],
                   fill=TEAL, width=7)
    # antenna with crescent tip
    d.line([CX, CY - 215, CX, CY - 278], fill=CREAM, width=12)
    d.ellipse([CX - 27, CY - 330, CX + 27, CY - 276], fill=AMBER)
    d.ellipse([CX - 4, CY - 336, CX + 42, CY - 282], fill=NAVY)

    # --- lettering -------------------------------------------------------
    arc_text(img, "NIGHT SHIFT", 386, -90, 66, CREAM)
    arc_text(img, "OPERATOR", 374, 90, 62, CREAM, flip=True)
    d = ImageDraw.Draw(img)
    # side rivets separating top and bottom legends
    for x in (CX - 386, CX + 386):
        star(d, x, CY, 24, ORANGE)
    # EST. 03:00 ribbon under the chin of the patch field
    d.rounded_rectangle([CX - 128, CY + 258, CX + 128, CY + 314],
                        radius=26, fill=ORANGE)
    d.rounded_rectangle([CX - 128, CY + 258, CX + 128, CY + 314],
                        radius=26, outline=CREAM, width=6)
    d.text((CX, CY + 287), "EST. 03:00", font=font(40),
           fill=CREAM, anchor="mm")
    # chest details: lightning bolt (left) and duty star (right)
    bx, by = CX - 118, CY + 196
    d.polygon([(bx + 14, by - 42), (bx - 20, by + 8), (bx + 2, by + 8),
               (bx - 14, by + 44), (bx + 24, by - 6), (bx + 2, by - 6)],
              fill=AMBER)
    star(d, CX + 118, CY + 198, 30, TEAL)
    # redraw the patch rim so nothing spills past the sleeve edge,
    # then add a dashed stitch ring just inside it
    d.ellipse([52, 52, S - 52, S - 52], outline=ORANGE, width=34)
    d.ellipse([86, 86, S - 86, S - 86], outline=CREAM, width=10)
    for i in range(72):
        a0 = math.radians(i * 5)
        a1 = math.radians(i * 5 + 2.6)
        r = 444
        d.line([CX + r * math.cos(a0), CY + r * math.sin(a0),
                CX + r * math.cos(a1), CY + r * math.sin(a1)],
               fill=INK, width=5)

    os.makedirs("/output", exist_ok=True)
    img.convert("RGB").save("/output/entry.png", optimize=True)
    print("wrote /output/entry.png")


if __name__ == "__main__":
    main()
