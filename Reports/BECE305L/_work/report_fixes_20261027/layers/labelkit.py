"""Label HFSS view exports: trim white space, map model millimetres to pixels, draw lettered callouts with leader lines
in side columns and small in-place tags, plus a scale bar and axis note."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = r"C:\Windows\Fonts\arialbd.ttf"
FONT_R = r"C:\Windows\Fonts\arial.ttf"
INK = (20, 33, 61)
ACCENT = (200, 30, 45)


def content_bbox(im, ignore_corners=True):
    a = np.asarray(im.convert("L"))
    m = a < 242
    h, w = m.shape
    if ignore_corners:  # Ansys watermark (top right) and view triad (bottom left)
        m[: int(h * 0.09), int(w * 0.80):] = False
        m[int(h * 0.80):, : int(w * 0.16)] = False
    ys, xs = np.nonzero(m)
    return xs.min(), ys.min(), xs.max(), ys.max()


class View:
    """Orthographic or isometric view with a linear mm -> px map fitted to the content box of the raw export."""

    def __init__(self, path, proj, world_box, pad=40, pad_y=None):
        raw = Image.open(path).convert("RGB")
        pad_y = pad if pad_y is None else pad_y
        x0, y0, x1, y1 = content_bbox(raw)
        self.proj = proj
        (u0, v0), (u1, v1) = world_box  # projected-world box of the visible content (u right, v up)
        s = ((x1 - x0) / (u1 - u0) + (y1 - y0) / (v1 - v0)) / 2
        self.s = s
        self.check = ((x1 - x0) / (u1 - u0), (y1 - y0) / (v1 - v0))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
        crop = (max(0, x0 - pad), max(0, y0 - pad_y), min(raw.width, x1 + pad), min(raw.height, y1 + pad_y))
        self.img = raw.crop(crop)
        self.ox = cx - crop[0] - s * cu
        self.oy = cy - crop[1] + s * cv

    def px(self, p):
        u, v = self.proj(*p)
        return self.ox + self.s * u, self.oy - self.s * v


def top(x, y, z):
    return x, y


def front(x, y, z):
    return x, z


def right(x, y, z):
    return y, z


def iso(x, y, z):
    c, s = np.cos(np.pi / 6), np.sin(np.pi / 6)
    return (x + y) * c, (y - x) * s + z


def proj_box(proj, pts):
    uv = np.array([proj(*p) for p in pts])
    return (uv[:, 0].min(), uv[:, 1].min()), (uv[:, 0].max(), uv[:, 1].max())


class FitView(View):
    """Like View, but the mm -> px map is fitted by least squares to known point pairs (for cropped exports)."""

    def __init__(self, path, proj, pairs, pad=40):
        raw = Image.open(path).convert("RGB")
        x0, y0, x1, y1 = content_bbox(raw)
        uv = np.array([proj(*p) for p, _ in pairs])
        xy = np.array([q for _, q in pairs], float)
        A = np.c_[np.r_[uv[:, 0], -uv[:, 1]], np.r_[np.ones(len(uv)), np.zeros(len(uv))],
                  np.r_[np.zeros(len(uv)), np.ones(len(uv))]]
        sol, *_ = np.linalg.lstsq(A, np.r_[xy[:, 0], xy[:, 1]], rcond=None)
        s, tx, ty = sol
        crop = (max(0, x0 - pad), max(0, y0 - pad), min(raw.width, x1 + pad), min(raw.height, y1 + pad))
        self.proj, self.s, self.img = proj, s, raw.crop(crop)
        self.ox, self.oy = tx - crop[0], ty - crop[1]
        self.check = np.abs(A @ sol - np.r_[xy[:, 0], xy[:, 1]]).max()


def render(view, callouts, tags=(), out=None, fs=None, col_w=None, scale_mm=None, axes=None, title=None, lines=(), dims=()):
    """callouts: list of (label, (x,y,z) or [(x,y,z),...], side or None). Labels sit in a left or right column at
    the height of their anchor (spread to avoid overlap). tags: (text, (x,y,z), dx, dy) drawn next to the point."""
    img = view.img
    W, H = img.size
    fs = fs or max(40, int(W * 0.022))
    r = int(fs * 0.85)
    col_w = col_w or int(fs * 3.2)
    canvas = Image.new("RGB", (W + 2 * col_w, H + int(fs * 3.6)), "white")
    canvas.paste(img, (col_w, 0))
    d = ImageDraw.Draw(canvas)
    f = ImageFont.truetype(FONT, fs)
    fsmall = ImageFont.truetype(FONT, int(fs * 0.72))
    freg = ImageFont.truetype(FONT_R, int(fs * 0.8))

    def P(p):
        x, y = view.px(p)
        return x + col_w, y

    for p1, p2 in lines:   # dashed reference lines (e.g. the x = 0 symmetry plane)
        (xa, ya), (xb, yb_) = P(p1), P(p2)
        n = int(np.hypot(xb - xa, yb_ - ya) // (fs * 0.6)) or 1
        for k in range(0, n, 2):
            t0, t1 = k / n, min(1, (k + 1) / n)
            d.line([(xa + (xb - xa) * t0, ya + (yb_ - ya) * t0), (xa + (xb - xa) * t1, ya + (yb_ - ya) * t1)],
                   fill=(30, 90, 200), width=max(4, fs // 10))
    for p1, p2, text in dims:
        (xa, ya), (xb, yb_) = P(p1), P(p2)
        wd = max(3, fs // 14)
        d.line([(xa, ya), (xb, yb_)], fill=INK, width=wd)
        L_ = np.hypot(xb - xa, yb_ - ya) or 1
        ux, uy = (xb - xa) / L_, (yb_ - ya) / L_
        h = fs * 0.35
        for (x_, y_, sgn) in ((xa, ya, 1), (xb, yb_, -1)):
            d.polygon([(x_, y_), (x_ + sgn * (ux * h - uy * h * 0.45), y_ + sgn * (uy * h + ux * h * 0.45)),
                       (x_ + sgn * (ux * h + uy * h * 0.45), y_ + sgn * (uy * h - ux * h * 0.45))], fill=INK)
        mx, my = (xa + xb) / 2, (ya + yb_) / 2
        tb = d.textbbox((mx, my), text, font=fsmall, anchor="mm")
        if abs(ux) < abs(uy):   # vertical dimension: text to the right of the arrow
            tb = d.textbbox((mx + fs * 0.25, my), text, font=fsmall, anchor="lm")
            d.rectangle([tb[0] - 4, tb[1] - 3, tb[2] + 4, tb[3] + 3], fill="white")
            d.text((mx + fs * 0.25, my), text, font=fsmall, fill=INK, anchor="lm")
        else:
            tb = d.textbbox((mx, my - fs * 0.25), text, font=fsmall, anchor="mb")
            d.rectangle([tb[0] - 4, tb[1] - 3, tb[2] + 4, tb[3] + 3], fill="white")
            d.text((mx, my - fs * 0.25), text, font=fsmall, fill=INK, anchor="mb")
    items = []
    for lab, anchors, side in callouts:
        anchors = anchors if isinstance(anchors, list) else [anchors]
        pts = [P(a) for a in anchors]
        ax = np.mean([p[0] for p in pts])
        ay = np.mean([p[1] for p in pts])
        if isinstance(side, tuple):
            items.append([lab, pts, "P", ay, (ax + side[1] * fs, ay + side[2] * fs)])
            continue
        sd = side or ("L" if ax < col_w + W / 2 else "R")
        items.append([lab, pts, sd, ay])
    for sd in "LR":
        col = sorted([it for it in items if it[2] == sd], key=lambda it: it[3])
        gap = 2 * r + int(fs * 0.35)
        ys = [it[3] for it in col]
        for i in range(1, len(ys)):          # push down to keep spacing
            ys[i] = max(ys[i], ys[i - 1] + gap)
        over = (ys[-1] + r + 10 - H) if ys else 0
        if over > 0:                         # then shift up if the column runs off the bottom
            ys = [y - over for y in ys]
            for i in range(len(ys) - 2, -1, -1):
                ys[i] = min(ys[i], ys[i + 1] - gap)
        for it, y in zip(col, ys):
            it.append(max(r + 5, y))
    for it in items:
        lab, pts, sd = it[0], it[1], it[2]
        if sd == "P":
            lx, ly = it[4]
        else:
            ly = it[4]
            lx = col_w // 2 if sd == "L" else W + col_w + col_w // 2
        for (px_, py_) in pts:
            L_ = np.hypot(px_ - lx, py_ - ly) or 1
            ex, ey = lx + (px_ - lx) * r / L_, ly + (py_ - ly) * r / L_
            d.line([(ex, ey), (px_, py_)], fill=ACCENT, width=max(3, fs // 14))
            d.ellipse([px_ - fs * 0.18, py_ - fs * 0.18, px_ + fs * 0.18, py_ + fs * 0.18], fill=ACCENT)
        d.ellipse([lx - r, ly - r, lx + r, ly + r], fill="white", outline=INK, width=max(3, fs // 12))
        d.text((lx, ly), lab, font=f if len(lab) < 3 else fsmall, fill=INK, anchor="mm")
    for text, p, dx, dy in tags:
        x, y = P(p)
        x, y = x + dx * fs, y + dy * fs
        tb = d.textbbox((x, y), text, font=fsmall, anchor="mm")
        d.rectangle([tb[0] - 6, tb[1] - 4, tb[2] + 6, tb[3] + 4], fill="white", outline=INK, width=2)
        d.text((x, y), text, font=fsmall, fill=INK, anchor="mm")
    yb = H + int(fs * 1.2)
    if scale_mm:
        L = view.s * scale_mm
        x0 = col_w
        d.line([(x0, yb), (x0 + L, yb)], fill=INK, width=max(4, fs // 10))
        for xx in (x0, x0 + L):
            d.line([(xx, yb - fs * 0.3), (xx, yb + fs * 0.3)], fill=INK, width=max(4, fs // 10))
        d.text((x0 + L + fs * 0.5, yb), "%g mm" % scale_mm, font=freg, fill=INK, anchor="lm")
    if axes:
        d.text((col_w, yb + fs * 1.25), axes, font=freg, fill=INK, anchor="lm")
    if out:
        canvas.save(out, dpi=(300, 300))
    return canvas
