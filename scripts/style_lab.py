#!/usr/bin/env python3
"""Style lab: restyle a character from its sheet, in code, with no image model.

Steps (each is a subcommand; run them in order):
  cutout   cut a person out of a photo or one panel of a sheet  -> RGBA PNG
  join     put a head cut-out (sheet panel 1) on a body cut-out (panel 3) -> RGBA PNG
  reshape  change the proportions (chibi, kid3d, storybook, fashion ...) -> RGBA PNG
  style    draw the cut-out in one style                       -> JPG (or PNG with --transparent)
  board    every style (or a list) side by side on one board   -> JPG

Needs: python3, numpy, opencv-contrib-python-headless, scipy, pillow.
  pip install numpy opencv-contrib-python-headless scipy pillow

Code can change proportions, shapes, line, colour and finish. It cannot change a pose,
turn the head or redraw a face: for those, use the image-model prompt in
references/style-catalogue.md with the sheet attached.
"""
import argparse, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

RNG = np.random.default_rng(7)

# ---------------------------------------------------------------- input / output
def load_rgba(path):
    a = np.array(Image.open(path).convert('RGBA'))
    return a

def save_rgba(path, a):
    Image.fromarray(a).save(path)

def crop_alpha(a, pad=0):
    ys, xs = np.nonzero(a[..., 3] > 10)
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + 1 + pad, a.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + 1 + pad, a.shape[1])
    return a[y0:y1, x0:x1]

def split(a):
    bgr = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2BGR)
    m = ((a[..., 3] > 128) * 255).astype(np.uint8)
    return bgr, m

# ---------------------------------------------------------------- 1 cutout
def grabcut(img, rect, iters=6):
    mask = np.zeros(img.shape[:2], np.uint8)
    bg = np.zeros((1, 65), np.float64); fg = np.zeros((1, 65), np.float64)
    cv2.grabCut(img, mask, rect, bg, fg, iters, cv2.GC_INIT_WITH_RECT)
    m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = np.where(lab == big, 255, 0).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    return cv2.GaussianBlur(m, (3, 3), 0)

def cmd_cutout(a):
    img = cv2.imread(a.image)
    if img is None: sys.exit(f'cannot read {a.image}')
    if a.panel:
        w = img.shape[1] // a.panels
        img = img[:, (a.panel - 1) * w:a.panel * w].copy()
    h, w = img.shape[:2]
    mx, my = max(int(w * a.margin), 2), max(int(h * a.margin * 4), 2)
    m = grabcut(img, (mx, my, w - 2 * mx, h - my - max(int(h * 0.04), 2)))
    out = np.dstack([cv2.cvtColor(img, cv2.COLOR_BGR2RGB), m])
    save_rgba(a.out, crop_alpha(out))
    print('wrote', a.out)

# ---------------------------------------------------------------- 2 join head + body
def cmd_join(a):
    """Head from the face panel, body from the headless body panel.
    --scale shrinks the head panel to body size; --chin is the chin's height in the head
    image (0-1); --neck is where the chin lands on the body (0-1 from the body's top).
    Defaults suit a four-panel sheet; check the result and nudge if the neck looks wrong."""
    head = crop_alpha(load_rgba(a.head)); body = crop_alpha(load_rgba(a.body))
    hh, hw = head.shape[:2]; bh, bw = body.shape[:2]
    chin = int(hh * a.chin)
    hc = head[:chin + int(hh * 0.09)].copy()
    n = max(int(hh * 0.09), 2)
    fade = np.ones(hc.shape[0], np.float32); fade[-n:] = np.linspace(1, 0, n)
    hc[..., 3] = (hc[..., 3] * fade[:, None]).astype(np.uint8)
    s = a.scale if a.scale else (bw * 0.42) / hw
    hs = cv2.resize(hc, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    top = hs.shape[0]
    can = np.zeros((bh + top, max(bw, hs.shape[1]), 4), np.uint8)
    bx = (can.shape[1] - bw) // 2
    can[top:, bx:bx + bw] = body
    ox = bx + int(bw * a.center) - hs.shape[1] // 2
    oy = top + int(bh * a.neck) - int(chin * s)
    H, W = can.shape[:2]; h, w = hs.shape[:2]
    x0, y0 = max(ox, 0), max(oy, 0); x1, y1 = min(ox + w, W), min(oy + h, H)
    src = hs[y0 - oy:y1 - oy, x0 - ox:x1 - ox].astype(np.float32); dst = can[y0:y1, x0:x1].astype(np.float32)
    al = src[..., 3:] / 255
    dst[..., :3] = src[..., :3] * al + dst[..., :3] * (1 - al); dst[..., 3:] = np.maximum(dst[..., 3:], src[..., 3:])
    can[y0:y1, x0:x1] = dst.astype(np.uint8)
    save_rgba(a.out, crop_alpha(can))
    print('wrote', a.out)

# ---------------------------------------------------------------- 3 reshape
LOOKS = {  # (head height x, head width x, body height x, body width x, hem width x)
    'natural':   (1.0, 1.0, 1.0, 1.0, 1.0),
    'chibi':     (2.0, 2.0, 0.42, 1.22, 1.3),   # about 3 heads tall
    'kid3d':     (1.55, 1.5, 0.62, 1.3, 1.42),  # 3D animated family-film kid proportions
    'storybook': (1.35, 1.4, 0.82, 1.42, 1.55), # round and soft
    'fashion':   (0.78, 0.78, 1.45, 0.75, 1.1), # about 9 heads tall
    'aline':     (0.95, 0.95, 1.15, 0.9, 1.75), # retro poster triangle
    'squat':     (1.25, 1.25, 0.85, 1.3, 1.45), # paper toy
}

def bulge(img, cx, cy, r, k):
    h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = xx - cx, yy - cy; d = np.sqrt(dx * dx + dy * dy) / r
    f = np.where(d < 1, 1 - k * (1 - d) ** 2, 1)
    return cv2.remap(img, (cx + dx * f).astype(np.float32), (cy + dy * f).astype(np.float32), cv2.INTER_CUBIC)

def reshape(A, look, head_frac, eyes=None, eye_scale=0.0):
    A = crop_alpha(A)
    H0, W0 = A.shape[:2]
    if eyes and eye_scale > 0:
        for ex, ey in eyes:
            A = bulge(A, ex * W0, ey * H0, 0.075 * W0, eye_scale)
    hy, hx, by, bx, hem = LOOKS[look]
    head_end = int(H0 * head_frac); mid = head_end + int((H0 - head_end) * 0.35)
    bands = [(0, head_end, head_end * hy, hx, hx),
             (head_end, mid, (mid - head_end) * by, bx, bx),
             (mid, H0, (H0 - mid) * by, bx, hem)]
    ys, ws = [], []
    for y0, y1, dh, w0, w1 in bands:
        t = np.linspace(0, 1, max(int(dh), 1), endpoint=False)
        ys.append(y0 + (y1 - y0) * t); ws.append(w0 + (w1 - w0) * t)
    ys = np.concatenate(ys)
    ws = cv2.GaussianBlur(np.concatenate(ws).reshape(-1, 1).astype(np.float32), (0, 0), max(H0 * 0.012, 2)).ravel()
    cols = np.nonzero(A[..., 3].max(0) > 10)[0]; CX = (cols.min() + cols.max()) / 2
    out_w = int(W0 * max(hx, bx, hem) * 1.1)
    X = np.arange(out_w) - out_w / 2
    mx = (CX + X[None, :] / ws[:, None]).astype(np.float32)
    my = np.repeat(ys[:, None], len(X), 1).astype(np.float32)
    R = cv2.remap(A, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return crop_alpha(R)

def parse_eyes(s):
    if not s: return None
    v = [float(x) for x in s.split(',')]
    return [(v[0], v[1]), (v[2], v[3])]

def cmd_reshape(a):
    R = reshape(load_rgba(a.cutout), a.look, a.head, parse_eyes(a.eyes), a.eye_scale)
    save_rgba(a.out, R); print('wrote', a.out)

# ---------------------------------------------------------------- helpers for styles
def smooth(img, n=8, d=9, sc=45, ss=9):
    s = img.copy()
    for _ in range(n): s = cv2.bilateralFilter(s, d, sc, ss)
    return s

def kmeans(img, m, k):
    px = img[m > 0].reshape(-1, 3).astype(np.float32)
    _, lab, cen = cv2.kmeans(px, k, None, (3, 20, 1), 3, cv2.KMEANS_PP_CENTERS)
    out = img.copy(); out[m > 0] = cen[lab.ravel()].astype(np.uint8)
    L = np.full(m.shape, -1); L[m > 0] = lab.ravel()
    return out, L, cen

def edges(img, th=11, b=7):
    g = cv2.medianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), b)
    return cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, th, 4)

def outline(m, k=5):
    return cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((k, k), np.uint8))

def red_mask(bgr, min_frac=0.002, max_frac=0.03):
    """Small strong-red props (yarn, a flag), ignoring specks such as lips and big red clothes."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    r = (((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 110) & (hsv[..., 2] > 50)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(r, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)))
    keep = np.zeros(n, bool); a_ = st[1:, cv2.CC_STAT_AREA]; keep[1:] = (a_ >= min_frac * r.size) & (a_ <= max_frac * r.size)
    return keep[lab] & (r > 0)

def gold_mask(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    return (hsv[..., 0] > 12) & (hsv[..., 0] < 32) & (hsv[..., 1] > 80) & (hsv[..., 2] > 80)

def keep_accent(out, bgr, col=(50, 40, 190)):
    """Small strong-red props (yarn, flags) vanish in posterised styles: paint them back."""
    r = red_mask(bgr)
    if r.mean() < 0.02: out[r] = col
    return out

def height_normals(bgr, m):
    dist = cv2.distanceTransform(m, cv2.DIST_L2, 5); dist = np.sqrt(dist / (dist.max() + 1e-6))
    lum = cv2.GaussianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, (0, 0), 6)
    Hf = cv2.GaussianBlur(dist + lum * 0.25, (0, 0), 5) * 60
    gx = cv2.Sobel(Hf, cv2.CV_32F, 1, 0, ksize=5) / 32; gy = cv2.Sobel(Hf, cv2.CV_32F, 0, 1, ksize=5) / 32
    N = np.dstack([-gx, -gy, np.ones_like(gx)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
    return Hf, N, dist

LIGHT = np.array([-0.45, -0.55, 0.7]); LIGHT /= np.linalg.norm(LIGHT)
HALF = (LIGHT + [0, 0, 1]) / np.linalg.norm(LIGHT + [0, 0, 1])

def noise(h, w, s=1.0, amt=6):
    return cv2.GaussianBlur(RNG.standard_normal((h, w)).astype(np.float32), (0, 0), s) * amt

# backgrounds (BGR)
def grad(h, w, c1, c2):
    t = np.linspace(0, 1, h)[:, None, None]
    return (np.array(c1, np.float32) * (1 - t) + np.array(c2, np.float32) * t).repeat(w, 1)

def paper(h, w, c, amt=6):
    b = np.zeros((h, w, 3), np.float32); b[:] = c; return b + noise(h, w, 1, amt)[..., None]

# ---------------------------------------------------------------- styles
# Each returns (figure BGR, figure mask, background maker, shadow?)
def s_flat(bgr, m):
    return bgr, m, lambda h, w: grad(h, w, (238, 242, 246), (206, 218, 230)), True

def s_cel(bgr, m):
    s = smooth(bgr, 6); q, _, _ = kmeans(s, m, 9); e = edges(s, 11, 7)
    q = keep_accent(q, bgr); q[e == 0] = (30, 25, 25); q[outline(m) > 0] = (20, 20, 20)
    return q, m, lambda h, w: grad(h, w, (160, 215, 250), (110, 170, 235)), True

def s_soft3d(bgr, m):
    st = cv2.stylization(bgr, sigma_s=60, sigma_r=0.35); st = cv2.convertScaleAbs(st, alpha=1.15, beta=8)
    return st, m, lambda h, w: grad(h, w, (250, 235, 215), (225, 200, 175)), True

def s_toon3d(bgr, m):
    s = smooth(bgr, 10, 11, 35, 9)
    s = cv2.edgePreservingFilter(s, flags=1, sigma_s=40, sigma_r=0.25)
    hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.35, 0, 255); hsv[..., 2] = np.clip(hsv[..., 2] * 1.08 + 14, 0, 255)
    s = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    dark = (cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY) < 60)[..., None]
    s = np.where(dark, s * 0.6 + np.array([62, 40, 44], np.float32) * 0.4, s)
    Hf, N, dist = height_normals(bgr, m)
    diff = np.clip((N * LIGHT).sum(2), 0, 1); spec = np.clip((N * HALF).sum(2), 0, 1) ** 40
    rim = np.clip(1 - N[..., 2], 0, 1) ** 2.2 * np.clip(N[..., 0] * 0.8 + 0.4, 0, 1)
    ao = cv2.GaussianBlur((dist < 0.25).astype(np.float32), (0, 0), 12)
    out = s * (0.55 + 0.65 * diff - 0.25 * ao)[..., None] + spec[..., None] * np.array([200, 225, 255]) * 0.55 \
        + rim[..., None] * np.array([255, 220, 170]) * 0.55
    g = cv2.GaussianBlur(gold_mask(bgr).astype(np.float32), (0, 0), 2)
    out += (g * spec ** 0.4)[..., None] * np.array([120, 200, 255]) * 0.8
    return np.clip(out, 0, 255).astype(np.uint8), m, lambda h, w: grad(h, w, (245, 225, 200), (200, 160, 120)), True

def s_lowpoly(bgr, m):
    from scipy.spatial import Delaunay
    h, w = m.shape; s = smooth(bgr, 6); Hf, _, _ = height_normals(bgr, m)
    ed = cv2.Canny(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY), 40, 110)
    ys, xs = np.nonzero(ed); step = max(int(min(h, w) / 30), 8)
    pick = RNG.choice(len(ys), min(1400, len(ys)), replace=False) if len(ys) else []
    gp = [(x + RNG.uniform(-step / 5, step / 5), y + RNG.uniform(-step / 5, step / 5)) for y in range(0, h, step) for x in range(0, w, step)]
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)[::12, 0]
    pts = np.vstack([np.c_[xs[pick], ys[pick]], np.array(gp), c]).astype(np.float32); pts = np.clip(pts, 0, [w - 1, h - 1])
    out = np.zeros_like(bgr); om = np.zeros_like(m); red = red_mask(bgr)
    for t in Delaunay(pts).simplices:
        P = pts[t]; cx, cy = P.mean(0).astype(int)
        if m[cy, cx] == 0: continue
        x0, y0 = P.min(0).astype(int); x1, y1 = P.max(0).astype(int) + 1
        sub = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillConvexPoly(sub, (P - [x0, y0]).astype(np.int32), 1)
        px = s[y0:y1, x0:x1][sub > 0]
        col = px.mean(0) if len(px) else s[cy, cx].astype(float)
        z = Hf[P[:, 1].astype(int), P[:, 0].astype(int)] * 3
        n = np.cross([*(P[1] - P[0]), z[1] - z[0]], [*(P[2] - P[0]), z[2] - z[0]]); n /= np.linalg.norm(n) + 1e-6
        if n[2] < 0: n = -n
        if red[cy, cx]: col = np.array([50, 40, 190.])
        cv2.fillConvexPoly(out, P.astype(np.int32), tuple(float(v) for v in np.clip(col * (0.6 + 0.6 * max(0, n @ LIGHT)) + 8, 0, 255)), cv2.LINE_AA)
        cv2.fillConvexPoly(om, P.astype(np.int32), 255)
    def bg(H, W):
        b = np.zeros((H, W, 3), np.float32); s2 = max(H // 16, 40)
        for y in range(0, H, s2):
            for x in range(0, W, s2):
                base = np.array([235, 215, 190]) * (1 - y / H) + np.array([175, 150, 120]) * (y / H)
                cv2.fillConvexPoly(b, np.array([[x, y], [x + s2, y], [x, y + s2]]), tuple(float(v) for v in base * RNG.uniform(.95, 1.03)))
                cv2.fillConvexPoly(b, np.array([[x + s2, y], [x + s2, y + s2], [x, y + s2]]), tuple(float(v) for v in base * RNG.uniform(.9, 1.0)))
        return b
    return out, om, bg, True

BRICK_PAL = np.array([(33, 33, 33), (80, 74, 70), (160, 160, 160), (240, 240, 240), (43, 145, 200), (20, 105, 165),
                      (60, 180, 235), (40, 50, 200), (30, 30, 140), (150, 195, 230), (100, 130, 180), (185, 105, 40)], np.float32)

def s_bricks(bgr, m):
    h, w = m.shape; P = max(int(w / 36), 8); gw, gh = w // P, h // P
    sm = cv2.resize(smooth(bgr, 4), (gw, gh), interpolation=cv2.INTER_AREA).astype(np.float32)
    smm = cv2.resize(m, (gw, gh), interpolation=cv2.INTER_AREA)
    idx = np.argmin(((sm[..., None, :] - BRICK_PAL[None, None]) ** 2).sum(-1), -1)
    gold = cv2.resize(gold_mask(bgr).astype(np.uint8) * 255, (gw, gh), interpolation=cv2.INTER_AREA) > 100
    red = cv2.resize(red_mask(bgr).astype(np.uint8) * 255, (gw, gh), interpolation=cv2.INTER_AREA) > 60
    out = np.zeros((h, w, 3), np.float32); om = np.zeros((h, w), np.uint8)
    for j in range(gh):
        for i in range(gw):
            if smm[j, i] < 120: continue
            col = BRICK_PAL[7] if red[j, i] else BRICK_PAL[4] if gold[j, i] else BRICK_PAL[idx[j, i]]
            x, y = i * P, j * P; cx, cy, r = x + P // 2, y + P // 2, int(P * 0.32)
            out[y:y + P, x:x + P] = col; om[y:y + P, x:x + P] = 255
            out[y:y + 2, x:x + P] = np.clip(col * 1.25 + 20, 0, 255); out[y:y + P, x:x + 2] = np.clip(col * 1.15 + 12, 0, 255)
            out[y + P - 1, x:x + P] = col * 0.55; out[y:y + P, x + P - 1] = col * 0.6
            cv2.circle(out, (cx + 2, cy + 3), r, tuple(float(v) for v in col * 0.6), -1, cv2.LINE_AA)
            cv2.circle(out, (cx, cy), r, tuple(float(v) for v in np.clip(col * 1.08 + 6, 0, 255)), -1, cv2.LINE_AA)
            cv2.ellipse(out, (cx, cy), (max(r - 2, 1), max(r - 2, 1)), 0, 200, 290, tuple(float(v) for v in np.clip(col * 1.4 + 40, 0, 255)), 2, cv2.LINE_AA)
    def bg(H, W):
        b = np.zeros((H, W, 3), np.float32); b[:] = (245, 225, 200)
        b[int(H * 0.9):] = (90, 160, 70)
        return b
    return np.clip(out, 0, 255).astype(np.uint8), om, bg, True

def s_clay(bgr, m):
    h, w = m.shape
    s = smooth(bgr, 12); q, _, _ = kmeans(s, m, 7); q = cv2.medianBlur(q, 9)
    q = keep_accent(q, bgr, (45, 40, 175))
    q = np.where(((cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY) < 60) & ~red_mask(bgr))[..., None], np.array([58, 44, 50], np.uint8), q)
    fp = np.zeros((h, w), np.float32)
    for _ in range(int(h * w / 6000)):
        cx, cy = RNG.integers(0, w), RNG.integers(0, h); r = RNG.integers(14, 30)
        for k in range(3, r, 4): cv2.ellipse(fp, (int(cx), int(cy)), (int(k), int(k * .8)), RNG.uniform(0, 180), 0, 300, 1, 1, cv2.LINE_AA)
    Hf, _, _ = height_normals(bgr, m)
    H2 = Hf * 1.2 + noise(h, w, 14, 40) + cv2.GaussianBlur(fp, (0, 0), .8) * 1.5
    gx = cv2.Sobel(H2, cv2.CV_32F, 1, 0, ksize=5) / 32; gy = cv2.Sobel(H2, cv2.CV_32F, 0, 1, ksize=5) / 32
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    d = np.clip((n * LIGHT).sum(2), 0, 1); sp = np.clip((n * HALF).sum(2), 0, 1) ** 18
    out = q.astype(np.float32) * (0.5 + 0.7 * d)[..., None] + sp[..., None] * 40
    cm = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    cm = ((cv2.GaussianBlur(cm, (0, 0), 3) > 127) * 255).astype(np.uint8)
    def bg(H, W):
        b = grad(H, W, (200, 215, 225), (140, 160, 175)); fl = int(H * 0.89)
        b[fl:] = np.array([110, 140, 170]) + noise(H - fl, W, 3, 14)[..., None]; return b
    return np.clip(out, 0, 255).astype(np.uint8), cm, bg, True

def s_marker(bgr, m):
    h, w = m.shape; s = smooth(bgr, 8); q, _, _ = kmeans(s, m, 7)
    q = keep_accent(q, bgr, (50, 45, 205)).astype(np.float32)
    _, N, _ = height_normals(bgr, m); q[((N * LIGHT).sum(2) < 0.62) & (m > 0)] *= 0.72
    st = np.zeros((h, w), np.float32)
    for y in range(-w, h, 7): cv2.line(st, (0, y), (w, y + int(w * 0.35)), 1, 2)
    q *= (1 - 0.06 * cv2.GaussianBlur(st, (0, 0), .7))[..., None]
    e = cv2.dilate(cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY), (0, 0), 2), 30, 80), np.ones((3, 3), np.uint8))
    ol = outline(m, 7); far = (np.roll(m, -10, 1) == 0) | (np.roll(m, -10, 0) == 0)
    q[e > 0] = (28, 20, 26); q[(ol > 0) | ((cv2.dilate(ol, np.ones((9, 9), np.uint8)) > 0) & far & (m > 0))] = (20, 14, 20)
    def bg(H, W):
        b = paper(H, W, (235, 248, 252), 4); cv2.circle(b, (W // 2, int(H * 0.37)), int(W * 0.4), (120, 215, 245), -1); return b
    return np.clip(q, 0, 255).astype(np.uint8), m, bg, False

def s_collage(bgr, m):
    h, w = m.shape; s = smooth(bgr, 10); _, L, cen = kmeans(s, m, 6)
    def torn(mk):
        mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)); mk = cv2.morphologyEx(mk, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
        return ((cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 3) + noise(h, w, 2.5, 90)) > 127).astype(np.uint8) * 255
    pieces = [(m, (46, 36, 42))] + [(((L == k) * 255).astype(np.uint8), tuple(float(v) for v in cen[k])) for k in np.argsort(cen.sum(1))[1:]]
    r = red_mask(bgr)
    if r.mean() < 0.02: pieces.append(((r * 255).astype(np.uint8), (45, 40, 185)))
    out = np.zeros((h, w, 3), np.float32); om = np.zeros((h, w), np.uint8); dm = cv2.dilate(m, np.ones((5, 5), np.uint8))
    for mk, col in pieces:
        t = torn(mk) & dm; rim = cv2.dilate(t, np.ones((5, 5), np.uint8))
        sh = cv2.warpAffine(cv2.GaussianBlur(rim.astype(np.float32) / 255, (0, 0), 7), np.float32([[1, 0, 6], [0, 1, 9]]), (w, h))
        out *= (1 - 0.45 * sh * (om > 0))[..., None]; out[rim > 0] = (238, 245, 248); om |= rim
        tex = np.array(col, np.float32) + noise(h, w, 1.2, 9)[..., None]; out[t > 0] = tex[t > 0]
    return np.clip(out, 0, 255).astype(np.uint8), om, lambda H, W: paper(H, W, (205, 225, 240), 5), True

WOOD_PAL = np.array([(31, 27, 24), (176, 193, 198), (58, 156, 212), (164, 164, 159), (74, 122, 167), (196, 181, 154), (60, 50, 170), (235, 235, 230)], np.float32)

def s_woodcut(bgr, m):
    h, w = m.shape; s = smooth(bgr, 10)
    qi = np.argmin(((s.reshape(-1, 3).astype(np.float32)[:, None] - WOOD_PAL[None]) ** 2).sum(-1), 1).reshape(h, w)
    out = np.zeros((h, w, 3), np.float32); out[:] = (222, 236, 240)
    grain = (np.sin((np.arange(h)[:, None] + np.sin(np.arange(w)[None] / 40) * 12) / 5) * 5)[..., None]
    for k in range(len(WOOD_PAL)):
        mk = cv2.morphologyEx(((qi == k) & (m > 0)).astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        dx, dy = RNG.integers(-4, 5, 2); mk = np.roll(np.roll(mk, dy, 0), dx, 1)
        out[mk > 0] = (WOOD_PAL[k] + grain)[mk > 0]
    out[np.roll(red_mask(bgr), 2, 0)] = (60, 50, 170)
    key = cv2.dilate(cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY), (0, 0), 2.4), 25, 70), cv2.getStructuringElement(cv2.MORPH_RECT, (3, 2)))
    out[(key > 0) | (outline(m) > 0)] = (24, 27, 31)
    def bg(H, W):
        b = paper(H, W, (222, 236, 240), 5); t = np.linspace(1, 0, H)[:, None, None] ** 2.2
        b = b * (1 - t * 0.6) + np.array([150, 110, 60]) * t * 0.6; b[int(H * 0.89):] = (110, 160, 170)
        cv2.circle(b, (int(W * 0.83), int(H * 0.15)), int(W * 0.095), (60, 60, 200), -1); return b
    return np.clip(out, 0, 255).astype(np.uint8), m, bg, False

def s_popart(bgr, m):
    h, w = m.shape; s = smooth(bgr, 4); q, _, _ = kmeans(s, m, 6); g = cv2.cvtColor(q, cv2.COLOR_BGR2GRAY)
    dots = np.zeros((h, w), np.uint8); st = max(w // 50, 6)
    for y in range(0, h, st):
        for x in range(0, w, st):
            r = int((1 - g[y, x] / 255) * st * 0.6)
            if r > 0: cv2.circle(dots, (x, y), r, 255, -1)
    p = cv2.convertScaleAbs(q, alpha=1.3, beta=10); p[dots > 0] = (p[dots > 0] * 0.55).astype(np.uint8)
    p = keep_accent(p, bgr, (40, 40, 220)); p[edges(s, 13, 7) == 0] = (15, 15, 15); p[outline(m) > 0] = (10, 10, 10)
    def bg(H, W):
        b = np.zeros((H, W, 3), np.float32); b[:] = (60, 200, 250); s2 = max(W // 40, 12)
        for y in range(0, H, s2):
            for x in range(0, W, s2): cv2.circle(b, (x + (y // s2 % 2) * s2 // 2, y), s2 // 4, (40, 160, 235), -1)
        return b
    return p, m, bg, False

def s_oil(bgr, m):
    oil = cv2.xphoto.oilPainting(bgr, 9, 1) if hasattr(cv2, 'xphoto') else cv2.stylization(bgr, sigma_s=40, sigma_r=0.5)
    return oil, m, lambda h, w: grad(h, w, (90, 120, 150), (50, 70, 95)), True

def s_watercolour(bgr, m):
    h, w = m.shape; wc = cv2.stylization(bgr, sigma_s=100, sigma_r=0.5)
    wc = cv2.addWeighted(wc, 0.8, np.full_like(wc, 255), 0.2, 0)
    wa = cv2.GaussianBlur(m, (0, 0), 3).astype(np.float32)
    wa = np.clip(wa * 1.2 + noise(h, w, 4, 300) * (wa < 250), 0, 255).astype(np.uint8)
    ed = cv2.Canny(cv2.cvtColor(cv2.GaussianBlur(bgr, (0, 0), 2), cv2.COLOR_BGR2GRAY), 30, 80)
    wc[ed > 0] = (wc[ed > 0] * 0.6).astype(np.uint8)
    return wc, wa, lambda H, W: paper(H, W, (236, 242, 246), 8), False

def s_pencil(bgr, m):
    g, _ = cv2.pencilSketch(bgr, sigma_s=50, sigma_r=0.07, shade_factor=0.04)
    return cv2.cvtColor(g, cv2.COLOR_GRAY2BGR), m, lambda h, w: paper(h, w, (242, 244, 245), 5), False

def s_lineart(bgr, m):
    g = cv2.cvtColor(cv2.bilateralFilter(bgr, 9, 40, 7), cv2.COLOR_BGR2GRAY)
    e = cv2.dilate(cv2.Canny(cv2.GaussianBlur(g, (0, 0), 1.6), 25, 70), np.ones((2, 2), np.uint8))
    out = np.full_like(bgr, (240, 246, 250)); out[(e > 0) | (outline(m) > 0)] = (40, 30, 30)
    return out, m, lambda h, w: paper(h, w, (240, 246, 250), 3), False

def s_pixel(bgr, m):
    h, w = m.shape; th = 64; tw = max(int(w * th / h), 1)
    sm = cv2.resize(bgr, (tw, th), interpolation=cv2.INTER_AREA); mm = ((cv2.resize(m, (tw, th), interpolation=cv2.INTER_AREA) > 110) * 255).astype(np.uint8)
    if mm.sum():
        px = sm[mm > 0].astype(np.float32); k = min(10, len(px))
        _, lab, cen = cv2.kmeans(px, k, None, (3, 20, 1), 3, cv2.KMEANS_PP_CENTERS); sm[mm > 0] = cen[lab.ravel()].astype(np.uint8)
    ol = cv2.dilate(mm, np.ones((3, 3), np.uint8)) - mm
    full = np.where(ol[..., None] > 0, np.array([25, 15, 20], np.uint8), sm); fm = mm | ol
    f = max(h // th, 1)
    up = lambda x: cv2.resize(x, (x.shape[1] * f, x.shape[0] * f), interpolation=cv2.INTER_NEAREST)
    def bg(H, W):
        b = grad(max(H // 20, 2), max(W // 20, 2), (240, 200, 140), (180, 140, 220)); return cv2.resize(b, (W, H), interpolation=cv2.INTER_NEAREST)
    return up(full), up(fm), bg, False

def s_minimal(bgr, m):
    s = smooth(bgr, 12, 9, 70, 11); q, _, _ = kmeans(s, m, 4); q = cv2.medianBlur(q, 15)
    q = keep_accent(q, bgr); q[m == 0] = 0
    return q, m, lambda h, w: paper(h, w, (222, 236, 240), 0), False

def s_retro(bgr, m):
    h, w = m.shape; s = smooth(bgr, 8, 9, 60, 11); g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)
    out = np.zeros((h, w, 3), np.float32); out[:] = (200, 228, 240)
    l3 = (g < 60) & (m > 0); l2 = (g >= 60) & (g < 150) & (m > 0); l1 = (g >= 150) & (m > 0)
    sh = lambda b, dx, dy: np.roll(np.roll(b, dy, 0), dx, 1)
    out[l3 | l2] = (50, 35, 40); out[sh(l2, 10, 6)] = (70, 165, 220); out[sh(red_mask(bgr) & (m > 0), -6, 4)] = (60, 40, 150); out[l1] = (225, 238, 245)
    out = np.clip(out + noise(h, w, .8, 10)[..., None], 0, 255).astype(np.uint8)
    def bg(H, W):
        b = np.zeros((H, W, 3), np.float32); b[:] = (200, 228, 240); b[int(H * 0.84):] = (70, 165, 220)
        cv2.circle(b, (W // 2, int(H * 0.33)), int(W * 0.33), (60, 40, 150), -1); return b
    return out, m, bg, False

def s_crossstitch(bgr, m):
    """Woven wool / Sadu cross-stitch: one X of thread per grid cell, on linen."""
    h, w = m.shape; P = max(w // 60, 6); s = smooth(bgr, 6); q, _, _ = kmeans(s, m, 10)
    out = np.zeros((h, w, 3), np.float32); out[:] = (205, 225, 235); om = np.zeros((h, w), np.uint8)
    for y in range(0, h - P, P):
        for x in range(0, w - P, P):
            if m[y + P // 2, x + P // 2] < 128: continue
            col = tuple(float(v) for v in q[y + P // 2, x + P // 2]); dk = tuple(v * 0.7 for v in col)
            cv2.line(out, (x + 1, y + 1), (x + P - 2, y + P - 2), dk, max(P // 3, 2), cv2.LINE_AA)
            cv2.line(out, (x + P - 2, y + 1), (x + 1, y + P - 2), col, max(P // 3, 2), cv2.LINE_AA)
            om[y:y + P, x:x + P] = 255
    def bg(H, W):
        b = paper(H, W, (205, 225, 235), 4)
        for y in range(0, H, 4): b[y] *= 0.96
        return b
    return np.clip(out, 0, 255).astype(np.uint8), om, bg, False

def s_silhouette(bgr, m):
    out = np.zeros_like(bgr); out[:] = (30, 20, 25); out[(edges(bgr, 15, 9) == 0) & (m > 0)] = (50, 90, 120)
    def bg(H, W):
        b = grad(H, W, (120, 200, 250), (40, 90, 200)); cv2.circle(b, (W // 2, int(H * 0.4)), int(W * 0.26), (150, 225, 255), -1)
        return cv2.GaussianBlur(b, (0, 0), 20)
    return out, m, bg, False

STYLES = {
    'flat': s_flat, 'cel': s_cel, 'soft3d': s_soft3d, 'toon3d': s_toon3d, 'lowpoly': s_lowpoly, 'bricks': s_bricks,
    'clay': s_clay, 'marker': s_marker, 'collage': s_collage, 'woodcut': s_woodcut, 'popart': s_popart, 'oil': s_oil,
    'watercolour': s_watercolour, 'pencil': s_pencil, 'lineart': s_lineart, 'pixel': s_pixel, 'minimal': s_minimal,
    'retro': s_retro, 'crossstitch': s_crossstitch, 'silhouette': s_silhouette,
}
# the proportions each style looks best in (reshape first with this look unless --look is given)
STYLE_LOOK = {'toon3d': 'kid3d', 'lowpoly': 'kid3d', 'bricks': 'kid3d', 'clay': 'kid3d', 'marker': 'kid3d',
              'collage': 'squat', 'woodcut': 'kid3d', 'cel': 'chibi', 'soft3d': 'storybook', 'retro': 'aline',
              'pixel': 'chibi', 'lineart': 'fashion'}

def render(cut, style, look, head, eyes, eye_scale, size=(1000, 1500), transparent=False):
    A = cut
    lk = look or STYLE_LOOK.get(style, 'natural')
    if lk != 'natural': A = reshape(A, lk, head, eyes, eye_scale)
    else: A = crop_alpha(A)
    if max(A.shape[:2]) < 1400:  # styles work best at about 1400-2600 px tall
        f = 1800 / A.shape[0]; A = cv2.resize(A, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
    bgr, m = split(A)
    fig, fm, bg, shadow = STYLES[style](bgr, m)
    if transparent:
        return np.dstack([cv2.cvtColor(fig, cv2.COLOR_BGR2RGB), fm]), True
    CW, CH = size; h, w = fm.shape
    sc = min((CH - CH * 0.15) / h, (CW - 60) / w)
    fig = cv2.resize(fig, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
    fm = cv2.resize(fm, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
    fh, fw = fm.shape; x0 = (CW - fw) // 2; y0 = CH - int(CH * 0.075) - fh
    c = bg(CH, CW).astype(np.float32)
    if shadow:
        s = np.zeros((CH, CW), np.float32); cv2.ellipse(s, (CW // 2, y0 + fh - 2), (int(fw * .4), int(CH * 0.017)), 0, 0, 360, 1, -1)
        c *= 1 - cv2.GaussianBlur(s, (0, 0), 14)[..., None] * .4
    f = (fm.astype(np.float32) / 255)[..., None]
    c[y0:y0 + fh, x0:x0 + fw] = c[y0:y0 + fh, x0:x0 + fw] * (1 - f) + fig * f
    return np.clip(c, 0, 255).astype(np.uint8), False

def cmd_style(a):
    img, rgba = render(load_rgba(a.cutout), a.style, a.look, a.head, parse_eyes(a.eyes), a.eye_scale, transparent=a.transparent)
    if rgba: save_rgba(a.out, img)
    else: cv2.imwrite(a.out, img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print('wrote', a.out)

def cmd_board(a):
    names = list(STYLES) if a.styles == 'all' else a.styles.split(',')
    cut = load_rgba(a.cutout); tiles = []
    for n in names:
        img, _ = render(cut, n, a.look, a.head, parse_eyes(a.eyes), a.eye_scale)
        tiles.append((n, Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))))
        print('drew', n)
    cols = a.cols; TW, TH = 400, 600; rows = (len(tiles) + cols - 1) // cols
    b = Image.new('RGB', (cols * (TW + 10) + 10, rows * (TH + 46) + 10), (245, 239, 226)); d = ImageDraw.Draw(b)
    try: F = ImageFont.truetype('DejaVuSans-Bold.ttf', 24)
    except OSError: F = ImageFont.load_default()
    for i, (n, im) in enumerate(tiles):
        x = 10 + (i % cols) * (TW + 10); y = 10 + (i // cols) * (TH + 46)
        b.paste(im.resize((TW, TH)), (x, y)); d.text((x + 4, y + TH + 8), f'{i + 1}. {n}', font=F, fill=(60, 30, 30))
    b.save(a.out, quality=88); print('wrote', a.out)

# ---------------------------------------------------------------- CLI
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest='cmd', required=True)
    c = sp.add_parser('cutout', help='cut a person out of a photo or one sheet panel')
    c.add_argument('image'); c.add_argument('out')
    c.add_argument('--panel', type=int, help='which panel of a sheet (1 = left)'); c.add_argument('--panels', type=int, default=4)
    c.add_argument('--margin', type=float, default=0.008, help='side margin the person is inside (0-0.1); keep it small when cloth touches the frame edge')
    c.set_defaults(f=cmd_cutout)
    j = sp.add_parser('join', help='head cut-out (face panel) onto body cut-out (headless panel)')
    j.add_argument('head'); j.add_argument('body'); j.add_argument('out')
    j.add_argument('--scale', type=float, help='head scale; default makes the head 42%% of body width')
    j.add_argument('--chin', type=float, default=0.62, help='chin height in the head cut-out, 0-1 from top')
    j.add_argument('--neck', type=float, default=0.02, help='where the chin lands on the body, 0-1 from its top')
    j.add_argument('--center', type=float, default=0.5, help='neck x on the body, 0-1')
    j.set_defaults(f=cmd_join)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument('--head', type=float, default=0.19, help='where the head ends (chin), 0-1 of the full figure')
    common.add_argument('--eyes', help='bigger eyes: x1,y1,x2,y2 as 0-1 of the cut-out (kid looks)')
    common.add_argument('--eye-scale', type=float, default=0.45, help='0 = no change, 0.6 = much bigger')
    r = sp.add_parser('reshape', parents=[common], help='change proportions'); r.add_argument('cutout'); r.add_argument('out')
    r.add_argument('--look', choices=list(LOOKS), default='chibi'); r.set_defaults(f=cmd_reshape)
    s = sp.add_parser('style', parents=[common], help='draw one style'); s.add_argument('cutout'); s.add_argument('out')
    s.add_argument('--style', choices=list(STYLES), required=True); s.add_argument('--look', choices=list(LOOKS))
    s.add_argument('--transparent', action='store_true', help='PNG with alpha, for putting into a scene'); s.set_defaults(f=cmd_style)
    b = sp.add_parser('board', parents=[common], help='many styles on one board'); b.add_argument('cutout'); b.add_argument('out')
    b.add_argument('--styles', default='all', help='comma list, or all'); b.add_argument('--look', choices=list(LOOKS), help='one look for all tiles')
    b.add_argument('--cols', type=int, default=5); b.set_defaults(f=cmd_board)
    a = p.parse_args(); a.f(a)

if __name__ == '__main__':
    main()
