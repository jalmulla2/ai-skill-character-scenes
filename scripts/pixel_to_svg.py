"""Turn a Gemini pixel-character PNG into a clean SVG, plus a lineup PNG.

Usage:
    python pixel_to_svg.py character.png "Name"

Writes "<Name> Pixel.svg" and "<Name> Lineup.png" (the new character beside
the base figure at the same body scale) next to the input.
Needs only Pillow and numpy.
"""
import re
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

OUTLINE = (0x25, 0x25, 0x1D)
SHADOW_ROWS = [(-12, 24), (-16, 32), (-14, 28)]  # (offset from centre, width)


# ---------- 1. find the block grid ----------

def edge_positions(line):
    """Where the colour changes along one row or column (one position per edge)."""
    d = np.abs(np.diff(line.astype(np.int32), axis=0)).sum(axis=1)
    hot = d > 45
    out, i, n = [], 0, len(d)
    while i < n:
        if hot[i]:
            j = i
            while j + 1 < n and hot[j + 1]:
                j += 1
            out.append(i + int(np.argmax(d[i:j + 1])) + 0.5)  # edge between two pixels
            i = j + 1
        else:
            i += 1
    return out


def find_grid(a, axis):
    """Block size and offset along one axis. The one-block outline makes the
    block the most common run between two edges; every run is then a whole
    number of blocks, which pins the size to a fraction of a pixel."""
    lines = a if axis == 1 else a.transpose(1, 0, 2)
    runs, edges = [], []
    for row in lines[:: max(1, len(lines) // 400)]:
        e = edge_positions(row)
        edges += e
        runs += list(np.diff(e))
    runs = np.array([r for r in runs if r >= 5])
    if len(runs) == 0:
        sys.exit("No pixel grid found.")
    hist = np.bincount(np.round(runs).astype(int))
    hist[:5] = 0
    # smooth by +-1 px so blur does not split the peak
    sm = hist + np.roll(hist, 1) + np.roll(hist, -1)
    guess = float(np.argmax(sm[:60]))
    # fine-tune: the size (near the guess) at which all edges line up best
    e = np.array(edges)
    best = (0.0, guess, 0.0)
    for p in np.arange(guess - 1.5, guess + 1.5, 0.01):
        z = np.exp(2j * np.pi * e / p).mean()
        if abs(z) > best[0]:
            best = (abs(z), p, (np.angle(z) % (2 * np.pi)) / (2 * np.pi) * p)
    _, block, off = best
    return block, off


# ---------- 2. sample one colour per cell ----------

def sample_cells(a, px, ox, py, oy):
    h, w, _ = a.shape
    xs = np.arange(ox, w - px / 2, px)
    ys = np.arange(oy, h - py / 2, py)
    grid = np.zeros((len(ys), len(xs), 3), dtype=np.int32)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            x0, x1 = int(x + px * 0.3), int(x + px * 0.7) + 1
            y0, y1 = int(y + py * 0.3), int(y + py * 0.7) + 1
            cell = a[y0:y1, x0:x1].reshape(-1, 3)
            grid[j, i] = np.median(cell, axis=0)
    return grid


# ---------- 3. background, ground shadow, specks ----------

def dist(c1, c2):
    return float(np.sqrt(((np.asarray(c1, float) - np.asarray(c2, float)) ** 2).sum()))


def is_greyish(c):
    c = np.asarray(c, float)
    return c.max() - c.min() < 18 and 120 < c.mean() < 235


def remove_background(grid):
    h, w, _ = grid.shape
    border = np.concatenate([grid[0], grid[-1], grid[:, 0], grid[:, -1]])
    bg = np.median(border, axis=0)
    keep = np.ones((h, w), bool)
    q = deque()
    for j in range(h):
        for i in range(w):
            if (j in (0, h - 1) or i in (0, w - 1)) and dist(grid[j, i], bg) < 30:
                keep[j, i] = False
                q.append((j, i))
    while q:
        j, i = q.popleft()
        for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            y, x = j + dj, i + di
            if 0 <= y < h and 0 <= x < w and keep[y, x] and dist(grid[y, x], bg) < 30:
                keep[y, x] = False
                q.append((y, x))
    return keep


def drop_ground_shadow(grid, keep):
    """Grey cells at the very bottom, touching the background: the shadow under the feet.
    Grey higher up (a beard, a scarf) is never touched."""
    rows = np.where(keep.any(axis=1))[0]
    if len(rows) == 0:
        return keep
    bottom = rows.max()
    h, w = keep.shape
    changed = True
    while changed:
        changed = False
        for j in range(max(0, bottom - 5), bottom + 1):
            for i in range(w):
                if not keep[j, i] or not is_greyish(grid[j, i]):
                    continue
                touches = any(
                    0 <= j + dj < h and 0 <= i + di < w and not keep[j + dj, i + di]
                    for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1))
                )
                if touches:
                    keep[j, i] = False
                    changed = True
    return keep


def drop_small(keep, min_cells=4):
    h, w = keep.shape
    seen = np.zeros_like(keep)
    for j in range(h):
        for i in range(w):
            if keep[j, i] and not seen[j, i]:
                comp, q = [], deque([(j, i)])
                seen[j, i] = True
                while q:
                    y, x = q.popleft()
                    comp.append((y, x))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < h and 0 <= xx < w and keep[yy, xx] and not seen[yy, xx]:
                            seen[yy, xx] = True
                            q.append((yy, xx))
                if len(comp) < min_cells:
                    for y, x in comp:
                        keep[y, x] = False
    return keep


# ---------- 4. quantise ----------

def quantise(colours, k=16, iters=20):
    cols = np.asarray(colours, float)
    # start from the most common colours (coarse buckets), then k-means
    keys = (cols // 20).astype(int)
    uniq, inv, counts = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    order = np.argsort(-counts)
    centres = []
    for b in order:
        c = cols[inv == b].mean(0)
        if all(np.abs(c - d).max() > 14 for d in centres):
            centres.append(c)
        if len(centres) == k:
            break
    centres = np.array(centres)
    k = len(centres)
    for _ in range(iters):
        lab = ((cols[:, None, :] - centres[None]) ** 2).sum(2).argmin(1)
        for c in range(k):
            if (lab == c).any():
                centres[c] = cols[lab == c].mean(0)
    lab = ((cols[:, None, :] - centres[None]) ** 2).sum(2).argmin(1)
    centres = np.round(centres).astype(int)
    for c in range(k):
        if dist(centres[c], OUTLINE) < 22:  # near-black becomes the outline colour
            centres[c] = OUTLINE
    return centres, lab


# ---------- 5. write the SVG ----------

def hexc(c):
    return "#%02x%02x%02x" % tuple(int(v) for v in c)


def build_svg(cells, w, h, scale):
    """cells: {(x, y): '#rrggbb'} in grid units, already cropped."""
    feet_rows = [y for (_, y) in cells]
    bottom = max(feet_rows)
    feet_x = [x for (x, y) in cells if y >= bottom - 2]
    cx = (min(feet_x) + max(feet_x) + 1) // 2
    H = bottom + 4
    shadow = "".join(
        f"M{cx + off} {bottom + 1 + r}h{wd}v1h-{wd}z" for r, (off, wd) in enumerate(SHADOW_ROWS)
    )
    by_colour = {}
    for (x, y), c in cells.items():
        by_colour.setdefault(c, []).append((y, x))
    parts = [f'<path fill="#000" fill-opacity="0.18" d="{shadow}"/>']
    order = sorted(by_colour, key=lambda c: (c != hexc(OUTLINE), c))
    for c in order:
        pts = sorted(by_colour[c])
        d, run = [], None
        for y, x in pts + [(None, None)]:
            if run and y == run[0] and x == run[1] + run[2]:
                run[2] += 1
                continue
            if run:
                d.append(f"M{run[1]} {run[0]}h{run[2]}v1h-{run[2]}z")
            run = [y, x, 1] if y is not None else None
        parts.append(f'<path fill="{c}" d="{"".join(d)}"/>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {H}" '
        f'width="{round(w * scale)}" height="{round(H * scale)}" shape-rendering="crispEdges">'
        + "".join(parts)
        + "</svg>"
    ), H


# ---------- 6. lineup preview ----------

def rasterise(viewbox, paths, scale):
    _, _, w, h = (float(v) for v in viewbox.split())
    img = Image.new("RGBA", (int(w * scale), int(h * scale)), (0, 0, 0, 0))
    from PIL import ImageDraw
    dr = ImageDraw.Draw(img, "RGBA")
    for fill, d in paths:
        rgba = (0, 0, 0, 46) if fill == "#000" else tuple(int(fill[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
        for m in re.finditer(r"M(-?\d+) (-?\d+)h(\d+)v1h-\d+z", d):
            x, y, n = (int(v) for v in m.groups())
            dr.rectangle([round(x * scale), round(y * scale),
                          round((x + n) * scale) - 1, round((y + 1) * scale) - 1], fill=rgba)
    return img


def lineup(svg_text, out_png, char_scale, s=8):
    vb = re.search(r'viewBox="([^"]+)"', svg_text).group(1)
    paths = re.findall(r'<path fill="([^"]+)"(?: fill-opacity="[^"]+")? d="([^"]+)"', svg_text)
    a = rasterise(BASE_VIEWBOX, BASE_PATHS, s)
    b = rasterise(vb, paths, s * char_scale / 10)  # same body scale as the base
    H = max(a.height, b.height) + 2 * s
    canvas = Image.new("RGB", (a.width + b.width + 6 * s, H), (230, 230, 230))
    canvas.paste(a, (2 * s, H - s - a.height), a)        # feet on the same floor line
    canvas.paste(b, (4 * s + a.width, H - s - b.height), b)
    canvas.save(out_png)


# ---------- the base figure (Base Figure Pixel.svg) ----------

BASE_VIEWBOX = "0 0 60 76"
BASE_PATHS = [
    ("#000", "M18 73h24v1h-24zM14 74h32v1h-32zM16 75h28v1h-28z"),
    ("#25251d", "M24 9h13v1h-13zM22 10h2v1h-2zM37 10h2v1h-2zM20 11h2v1h-2zM39 11h2v1h-2zM19 12h1v1h-1zM41 12h1v1h-1zM18 13h1v1h-1zM42 13h1v1h-1zM17 14h1v1h-1zM43 14h1v1h-1zM17 15h1v1h-1zM43 15h1v1h-1zM16 16h1v1h-1zM44 16h1v1h-1zM16 17h1v1h-1zM44 17h1v1h-1zM15 18h1v1h-1zM45 18h1v1h-1zM15 19h1v1h-1zM45 19h1v1h-1zM15 20h1v1h-1zM45 20h1v1h-1zM15 21h1v1h-1zM45 21h1v1h-1zM15 22h1v1h-1zM45 22h1v1h-1zM15 23h1v1h-1zM45 23h1v1h-1zM15 24h1v1h-1zM45 24h1v1h-1zM15 25h1v1h-1zM45 25h1v1h-1zM14 26h3v1h-3zM45 26h1v1h-1zM13 27h1v1h-1zM17 27h1v1h-1zM28 27h2v1h-2zM39 27h2v1h-2zM45 27h1v1h-1zM13 28h1v1h-1zM28 28h2v1h-2zM39 28h2v1h-2zM45 28h1v1h-1zM13 29h1v1h-1zM28 29h2v1h-2zM39 29h2v1h-2zM45 29h1v1h-1zM13 30h1v1h-1zM28 30h2v1h-2zM39 30h2v1h-2zM45 30h1v1h-1zM13 31h1v1h-1zM45 31h1v1h-1zM14 32h1v1h-1zM18 32h1v1h-1zM45 32h1v1h-1zM15 33h3v1h-3zM45 33h1v1h-1zM16 34h2v1h-2zM44 34h1v1h-1zM17 35h1v1h-1zM44 35h1v1h-1zM18 36h1v1h-1zM43 36h1v1h-1zM19 37h2v1h-2zM42 37h1v1h-1zM20 38h3v1h-3zM40 38h2v1h-2zM21 39h4v1h-4zM38 39h2v1h-2zM20 40h2v1h-2zM25 40h13v1h-13zM39 40h2v1h-2zM18 41h2v1h-2zM41 41h2v1h-2zM17 42h1v1h-1zM43 42h1v1h-1zM16 43h1v1h-1zM44 43h1v1h-1zM15 44h1v1h-1zM44 44h1v1h-1zM14 45h1v1h-1zM45 45h1v1h-1zM13 46h1v1h-1zM41 46h1v1h-1zM46 46h1v1h-1zM13 47h1v1h-1zM22 47h1v1h-1zM41 47h1v1h-1zM46 47h1v1h-1zM12 48h1v1h-1zM21 48h2v1h-2zM42 48h1v1h-1zM47 48h1v1h-1zM12 49h1v1h-1zM21 49h1v1h-1zM42 49h1v1h-1zM47 49h1v1h-1zM11 50h1v1h-1zM21 50h1v1h-1zM42 50h1v1h-1zM48 50h1v1h-1zM11 51h1v1h-1zM20 51h1v1h-1zM43 51h1v1h-1zM48 51h1v1h-1zM11 52h1v1h-1zM20 52h1v1h-1zM43 52h1v1h-1zM48 52h1v1h-1zM10 53h1v1h-1zM19 53h1v1h-1zM43 53h1v1h-1zM49 53h1v1h-1zM10 54h1v1h-1zM19 54h1v1h-1zM43 54h1v1h-1zM49 54h1v1h-1zM10 55h1v1h-1zM19 55h4v1h-4zM41 55h3v1h-3zM49 55h1v1h-1zM10 56h1v1h-1zM19 56h1v1h-1zM23 56h18v1h-18zM43 56h1v1h-1zM49 56h1v1h-1zM10 57h1v1h-1zM19 57h1v1h-1zM43 57h1v1h-1zM46 57h1v1h-1zM49 57h1v1h-1zM10 58h1v1h-1zM16 58h1v1h-1zM19 58h1v1h-1zM43 58h1v1h-1zM46 58h1v1h-1zM49 58h1v1h-1zM10 59h1v1h-1zM16 59h1v1h-1zM19 59h1v1h-1zM43 59h3v1h-3zM48 59h1v1h-1zM11 60h1v1h-1zM17 60h2v1h-2zM43 60h1v1h-1zM47 60h1v1h-1zM12 61h1v1h-1zM17 61h1v1h-1zM43 61h4v1h-4zM13 62h5v1h-5zM43 62h1v1h-1zM17 63h1v1h-1zM32 63h2v1h-2zM43 63h1v1h-1zM17 64h1v1h-1zM31 64h1v1h-1zM43 64h1v1h-1zM17 65h1v1h-1zM30 65h2v1h-2zM43 65h1v1h-1zM17 66h1v1h-1zM30 66h2v1h-2zM42 66h2v1h-2zM18 67h12v1h-12zM32 67h11v1h-11zM19 68h1v1h-1zM28 68h1v1h-1zM32 68h1v1h-1zM41 68h1v1h-1zM19 69h1v1h-1zM27 69h1v1h-1zM32 69h1v1h-1zM40 69h1v1h-1zM19 70h1v1h-1zM27 70h1v1h-1zM32 70h1v1h-1zM40 70h1v1h-1zM19 71h1v1h-1zM27 71h1v1h-1zM32 71h1v1h-1zM41 71h1v1h-1zM19 72h1v1h-1zM27 72h1v1h-1zM32 72h2v1h-2zM42 72h1v1h-1zM19 73h9v1h-9zM33 73h10v1h-10z"),
    ("#be7f5f", "M24 10h13v1h-13zM22 11h5v1h-5zM37 11h2v1h-2zM20 12h4v1h-4zM39 12h2v1h-2zM19 13h4v1h-4zM41 13h1v1h-1zM18 14h4v1h-4zM42 14h1v1h-1zM18 15h3v1h-3zM17 16h4v1h-4zM43 16h1v1h-1zM17 17h3v1h-3zM16 18h4v1h-4zM44 18h1v1h-1zM16 19h3v1h-3zM16 20h3v1h-3zM16 21h3v1h-3zM16 22h3v1h-3zM16 23h3v1h-3zM16 24h3v1h-3zM16 25h3v1h-3zM17 26h2v1h-2zM18 27h1v1h-1zM15 28h1v1h-1zM18 28h1v1h-1zM18 29h2v1h-2zM14 30h2v1h-2zM18 30h2v1h-2zM14 31h3v1h-3zM18 31h2v1h-2zM34 31h3v1h-3zM15 32h3v1h-3zM19 32h2v1h-2zM34 32h3v1h-3zM44 32h1v1h-1zM18 33h3v1h-3zM44 33h1v1h-1zM18 34h4v1h-4zM43 34h1v1h-1zM18 35h5v1h-5zM43 35h1v1h-1zM19 36h5v1h-5zM42 36h1v1h-1zM21 37h5v1h-5zM40 37h2v1h-2zM23 38h6v1h-6zM37 38h3v1h-3zM25 39h13v1h-13zM22 40h3v1h-3zM38 40h1v1h-1zM20 41h19v1h-19zM40 41h1v1h-1zM18 42h4v1h-4zM26 42h11v1h-11zM42 42h1v1h-1zM17 43h2v1h-2zM43 43h1v1h-1zM16 44h2v1h-2zM15 45h2v1h-2zM44 45h1v1h-1zM14 46h2v1h-2zM22 46h1v1h-1zM45 46h1v1h-1zM14 47h2v1h-2zM21 47h1v1h-1zM42 47h1v1h-1zM13 48h2v1h-2zM23 48h1v1h-1zM41 48h1v1h-1zM43 48h1v1h-1zM46 48h1v1h-1zM13 49h1v1h-1zM20 49h1v1h-1zM22 49h2v1h-2zM43 49h1v1h-1zM12 50h2v1h-2zM20 50h1v1h-1zM22 50h1v1h-1zM43 50h1v1h-1zM47 50h1v1h-1zM12 51h2v1h-2zM19 51h1v1h-1zM21 51h2v1h-2zM42 51h1v1h-1zM44 51h1v1h-1zM12 52h1v1h-1zM19 52h1v1h-1zM21 52h2v1h-2zM42 52h1v1h-1zM44 52h1v1h-1zM11 53h2v1h-2zM18 53h1v1h-1zM20 53h3v1h-3zM42 53h1v1h-1zM44 53h1v1h-1zM48 53h1v1h-1zM11 54h2v1h-2zM18 54h1v1h-1zM20 54h4v1h-4zM42 54h1v1h-1zM44 54h1v1h-1zM11 55h1v1h-1zM18 55h1v1h-1zM23 55h3v1h-3zM40 55h1v1h-1zM44 55h1v1h-1zM11 56h1v1h-1zM18 56h1v1h-1zM44 56h1v1h-1zM46 56h1v1h-1zM11 57h1v1h-1zM44 57h1v1h-1zM47 57h1v1h-1zM11 58h1v1h-1zM44 58h2v1h-2zM48 58h1v1h-1zM11 59h2v1h-2zM17 59h2v1h-2zM47 59h1v1h-1zM12 60h2v1h-2zM16 60h1v1h-1zM44 60h3v1h-3zM13 61h4v1h-4zM20 68h8v1h-8zM33 68h8v1h-8zM20 69h2v1h-2zM33 69h3v1h-3zM20 70h2v1h-2zM33 70h3v1h-3zM20 71h1v1h-1zM33 71h3v1h-3zM20 72h2v1h-2zM23 72h1v1h-1zM25 72h1v1h-1zM34 72h4v1h-4zM39 72h1v1h-1z"),
    ("#de9e79", "M27 11h10v1h-10zM24 12h15v1h-15zM23 13h18v1h-18zM22 14h20v1h-20zM21 15h22v1h-22zM21 16h22v1h-22zM20 17h24v1h-24zM20 18h24v1h-24zM19 19h26v1h-26zM19 20h26v1h-26zM19 21h26v1h-26zM19 22h26v1h-26zM19 23h26v1h-26zM19 24h26v1h-26zM19 25h26v1h-26zM19 26h26v1h-26zM14 27h3v1h-3zM19 27h9v1h-9zM30 27h9v1h-9zM41 27h4v1h-4zM14 28h1v1h-1zM16 28h2v1h-2zM19 28h9v1h-9zM30 28h9v1h-9zM41 28h4v1h-4zM14 29h1v1h-1zM17 29h1v1h-1zM20 29h8v1h-8zM30 29h9v1h-9zM41 29h4v1h-4zM17 30h1v1h-1zM20 30h8v1h-8zM30 30h9v1h-9zM41 30h4v1h-4zM17 31h1v1h-1zM20 31h14v1h-14zM37 31h8v1h-8zM21 32h13v1h-13zM37 32h7v1h-7zM21 33h23v1h-23zM22 34h21v1h-21zM23 35h20v1h-20zM24 36h18v1h-18zM26 37h14v1h-14zM29 38h8v1h-8zM39 41h1v1h-1zM22 42h4v1h-4zM37 42h5v1h-5zM19 43h24v1h-24zM18 44h26v1h-26zM17 45h27v1h-27zM16 46h6v1h-6zM23 46h18v1h-18zM42 46h3v1h-3zM16 47h5v1h-5zM23 47h18v1h-18zM43 47h3v1h-3zM15 48h6v1h-6zM24 48h17v1h-17zM44 48h2v1h-2zM14 49h6v1h-6zM24 49h18v1h-18zM44 49h3v1h-3zM14 50h6v1h-6zM23 50h19v1h-19zM44 50h3v1h-3zM14 51h5v1h-5zM23 51h19v1h-19zM45 51h3v1h-3zM13 52h6v1h-6zM23 52h19v1h-19zM45 52h3v1h-3zM13 53h5v1h-5zM23 53h19v1h-19zM45 53h3v1h-3zM13 54h5v1h-5zM24 54h18v1h-18zM45 54h4v1h-4zM12 55h6v1h-6zM26 55h14v1h-14zM45 55h4v1h-4zM12 56h6v1h-6zM45 56h1v1h-1zM47 56h2v1h-2zM12 57h7v1h-7zM45 57h1v1h-1zM48 57h1v1h-1zM12 58h4v1h-4zM17 58h2v1h-2zM47 58h1v1h-1zM13 59h3v1h-3zM46 59h1v1h-1zM14 60h2v1h-2zM22 69h5v1h-5zM36 69h4v1h-4zM22 70h5v1h-5zM36 70h4v1h-4zM21 71h6v1h-6zM36 71h5v1h-5zM22 72h1v1h-1zM24 72h1v1h-1zM26 72h1v1h-1zM38 72h1v1h-1zM40 72h2v1h-2z"),
    ("#8a5a48", "M15 29h2v1h-2zM16 30h1v1h-1z"),
    ("#66605a", "M20 56h3v1h-3zM41 56h2v1h-2zM20 57h4v1h-4zM41 57h2v1h-2zM20 58h4v1h-4zM42 58h1v1h-1zM20 59h3v1h-3zM19 60h4v1h-4zM18 61h4v1h-4zM18 62h4v1h-4zM30 62h1v1h-1zM34 62h2v1h-2zM18 63h4v1h-4zM30 63h2v1h-2zM34 63h1v1h-1zM18 64h4v1h-4zM30 64h1v1h-1zM32 64h3v1h-3zM18 65h4v1h-4zM32 65h3v1h-3zM42 65h1v1h-1zM18 66h6v1h-6zM29 66h1v1h-1zM32 66h4v1h-4z"),
    ("#86817b", "M24 57h17v1h-17zM24 58h18v1h-18zM23 59h20v1h-20zM23 60h20v1h-20zM22 61h21v1h-21zM22 62h8v1h-8zM31 62h3v1h-3zM36 62h7v1h-7zM22 63h8v1h-8zM35 63h8v1h-8zM22 64h8v1h-8zM35 64h8v1h-8zM22 65h8v1h-8zM35 65h7v1h-7zM24 66h5v1h-5zM36 66h6v1h-6z"),
]


# ---------- main ----------

def convert(png_path, name):
    a = np.asarray(Image.open(png_path).convert("RGB"))
    px, ox = find_grid(a, axis=1)
    py, oy = find_grid(a, axis=0)
    grid = sample_cells(a, px, ox, py, oy)
    keep = remove_background(grid)
    keep = drop_ground_shadow(grid, keep)
    keep = drop_small(keep)
    ys, xs = np.where(keep)
    if len(ys) == 0:
        sys.exit("No figure found: is the background a plain light grey?")
    centres, lab = quantise(grid[ys, xs])
    x0, y0 = xs.min() - 2, ys.min()
    cells = {(int(x - x0), int(y - y0)): hexc(centres[l]) for x, y, l in zip(xs, ys, lab)}
    w = int(xs.max() - x0 + 3)
    block = (px + py) / 2
    # same body scale as the set: 10x for 20 px blocks on a 2048 px wide image
    scale = 10 * block / (20 * a.shape[1] / 2048)
    svg, H = build_svg(cells, w, 0, scale)
    out = Path(png_path).with_name(f"{name} Pixel.svg")
    out.write_text(svg)
    lineup(svg, Path(png_path).with_name(f"{name} Lineup.png"), scale)
    print(f"block {px:.2f} x {py:.2f} px, grid {w} x {H}, {len(centres)} colours, scale {scale:.1f}x")
    print(f"wrote {out} and {name} Lineup.png")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    convert(sys.argv[1], sys.argv[2])
