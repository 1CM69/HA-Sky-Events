"""Draw the moon photo with the shadow for a given phase. No Home Assistant imports."""

from __future__ import annotations

from io import BytesIO
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SIZE = 600
# Clear space around the moon so it does not touch the edges of a card
MARGIN = 36


def moon_png(illumination: float, angle: float, latitude: float, photo: bytes) -> bytes:
    """illumination is 0-100; angle is 0-360 (0 new, 180 full)."""
    k = max(0.0, min(illumination / 100, 1.0))
    moon = Image.open(BytesIO(photo)).convert("RGB").resize((SIZE, SIZE))

    # Round cut-out with a smooth edge
    disc = Image.new("L", (SIZE * 4, SIZE * 4), 0)
    ImageDraw.Draw(disc).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
    disc = disc.resize((SIZE, SIZE), Image.LANCZOS)

    if k < 0.995:
        # Lit area, drawn as if waxing. The outer edge sits beyond the disc so
        # that blurring only softens the terminator.
        c = r = SIZE / 2
        steps = [-math.pi / 2 + math.pi * i / 180 for i in range(181)]
        outer = [(c + 1.12 * r * math.cos(a), c + 1.12 * r * math.sin(a)) for a in steps]
        inner = [
            (c + (1 - 2 * k) * r * math.cos(a), c + r * math.sin(a))
            for a in reversed(steps)
        ]
        lit = Image.new("L", (SIZE, SIZE), 0)
        ImageDraw.Draw(lit).polygon(outer + inner, fill=255)
        lit = lit.filter(ImageFilter.GaussianBlur(SIZE / 110))
        if angle > 180:
            lit = lit.transpose(Image.FLIP_LEFT_RIGHT)
        shade = ImageChops.invert(lit).point(lambda v: int(v * 0.9))
        moon = Image.composite(Image.new("RGB", moon.size, (5, 7, 13)), moon, shade)

    moon.putalpha(disc)
    # From south of the equator the whole moon appears upside down
    if latitude < 0:
        moon = moon.transpose(Image.ROTATE_180)
    canvas = Image.new("RGBA", (SIZE + 2 * MARGIN, SIZE + 2 * MARGIN), (0, 0, 0, 0))
    canvas.paste(moon, (MARGIN, MARGIN))
    out = BytesIO()
    canvas.save(out, "PNG")
    return out.getvalue()
