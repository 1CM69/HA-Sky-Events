"""Draw the moon photo with the shadow for a given phase. No Home Assistant imports."""

from __future__ import annotations

import base64


def moon_svg(illumination: float, angle: float, latitude: float, photo: bytes) -> bytes:
    """illumination is 0-100; angle is 0-360 (0 new, 180 full)."""
    k = max(0.0, min(illumination / 100, 1.0))
    width = round(100 * abs(1 - 2 * k), 2)
    sweep = 1 if k > 0.5 else 0
    # Lit side is drawn on the right when waxing, on the left when waning
    mirror = ' transform="scale(-1,1)"' if angle > 180 else ""
    # From south of the equator the whole moon appears upside down
    turn = ' transform="rotate(180)"' if latitude < 0 else ""
    # The outer edge sits beyond the disc so blurring only softens the terminator
    lit = (
        f"M0,-112 A112,112 0 0 1 0,112 L0,100 "
        f"A{width},100 0 0 {sweep} 0,-100 Z"
    )
    shadow = ""
    if k < 0.995:
        shadow = '<circle r="100" fill="#05070d" opacity="0.9" mask="url(#dark)"/>'
    image = base64.b64encode(photo).decode()
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-102 -102 204 204" '
        'width="800" height="800">'
        "<defs>"
        '<clipPath id="disc"><circle r="100"/></clipPath>'
        '<filter id="soft" x="-20%" y="-20%" width="140%" height="140%">'
        '<feGaussianBlur stdDeviation="1.8"/></filter>'
        '<mask id="dark" maskUnits="userSpaceOnUse" x="-120" y="-120" '
        'width="240" height="240">'
        '<rect x="-120" y="-120" width="240" height="240" fill="#fff"/>'
        f'<g filter="url(#soft)"><path d="{lit}" fill="#000"{mirror}/></g>'
        "</mask></defs>"
        f"<g{turn}>"
        f'<image href="data:image/jpeg;base64,{image}" x="-100" y="-100" '
        'width="200" height="200" clip-path="url(#disc)"/>'
        f"{shadow}</g></svg>"
    ).encode()
