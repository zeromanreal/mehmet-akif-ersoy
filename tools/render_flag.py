"""Render the waving Turkish flag used behind the portrait. Run: python3 tools/render_flag.py

The crescent and star keep the proportions of the Turkish Flag Law (G = flag width):
outer crescent 1/2 G, inner 2/5 G, centres 1/16 G apart, star circle 1/4 G. Needs numpy and Pillow.
"""
import pathlib

import numpy as np
from PIL import Image

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"


def star(x, y, cx, cy, r):
    """Five-pointed star, one point facing the crescent (left)."""
    a = np.arctan2(y - cy, -(x - cx))
    k = np.pi / 5
    a = np.abs((a + k) % (2 * k) - k)
    d = np.hypot(x - cx, y - cy)
    inner = np.cos(2 * k) / np.cos(k)
    # edge from the outer point (1, 0) to the inner point at angle k
    px, py = inner * np.cos(k), inner * np.sin(k)
    return (d * np.cos(a) / r - 1) * py - (d * np.sin(a) / r) * (px - 1) < 0


def render(name, w, h, g, cx, cy):
    s = 2
    y, x = np.mgrid[0:h * s, 0:w * s].astype(np.float32) / s
    u, v = x / h, y / h
    p1 = 2 * np.pi * (u * 0.95 + v * 0.22) + 0.5 * np.sin(2 * np.pi * v * 0.6)
    p2 = 2 * np.pi * (u * 2.1 - v * 0.35) + 1.1
    X = x + h * (0.012 * np.sin(p1) + 0.004 * np.sin(p2))
    Y = y + h * (0.020 * np.sin(p1 + 0.6) + 0.006 * np.sin(p2))
    crescent = (np.hypot(X - cx, Y - cy) < g / 4) & (np.hypot(X - cx - g / 16, Y - cy) >= g / 5)
    # star's left point sits 1/3 G from the inner circle's left edge
    sx = cx + g / 16 - g / 5 + g / 3 + g / 8
    white = crescent | star(X, Y, sx, cy, g / 8)
    light = 0.90 + 0.17 * np.cos(p1 + 0.3) + 0.05 * np.cos(p2) + 0.03 * np.cos(2 * p1)
    light = np.where(white, 1 - (1 - light) * 0.6, light)  # keep the white from going grey
    base = np.where(white[..., None], np.float32([250, 249, 247]), np.float32([227, 10, 23]))
    img = base * np.minimum(light, 1)[..., None] + 255 * np.clip(light - 1, 0, 1)[..., None] * 0.55
    img = Image.fromarray(img.clip(0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)
    img.save(OUT / name, quality=84, method=6)


render("bayrak.webp", 2400, 1000, 1180, 640, 500)
render("bayrak-dik.webp", 1000, 1120, 690, 432, 212)
