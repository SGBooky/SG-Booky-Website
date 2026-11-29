"""
Hand-authored smooth centerline for Ben + first-touch brush order.
Waypoints follow real handwriting; spline keeps the pen motion smooth.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.interpolate import splprep, splev
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent
SIG = ROOT / "ben-signature-lime@4x.png"
OUT_PATH = ROOT / "ben-signature-preview-path.json"
OUT_ORDER = ROOT / "ben-signature-preview-order.png"
OUT_DEBUG = ROOT / "_trace_debug.png"

# Hand-tuned centerline (x, y) in the 1512×740 signature space.
# Order = how you'd write Ben with a marker.
WAYPOINTS: list[tuple[float, float]] = [
    # B — start at top-left, sweep the top arch left→right
    (175, 250),
    (210, 200),
    (280, 145),
    (370, 105),
    (470, 80),
    (560, 78),
    (620, 95),
    # B — down into the upper bowl / spine
    (640, 140),
    (620, 200),
    (560, 255),
    (480, 285),
    (400, 295),
    (340, 320),
    # B — lower bowl + left flourish
    (300, 380),
    (260, 450),
    (220, 520),
    (185, 575),
    (160, 620),
    (200, 650),
    (280, 645),
    (380, 610),
    (480, 560),
    (560, 500),
    (600, 440),
    # connector into e
    (640, 400),
    (720, 390),
    (780, 400),
    # e loop (stay inside the letter)
    (800, 370),
    (840, 320),
    (900, 285),
    (970, 275),
    (1025, 310),
    (1035, 370),
    (1000, 420),
    (950, 455),
    (900, 470),
    (860, 455),
    # exit e into n
    (880, 410),
    (920, 360),
    # n — first arch
    (960, 310),
    (1010, 275),
    (1065, 280),
    (1105, 320),
    (1125, 380),
    (1130, 440),
    (1115, 500),
    (1095, 540),
    # n — second arch
    (1130, 510),
    (1170, 450),
    (1210, 380),
    (1255, 320),
    (1300, 285),
    (1345, 280),
    (1385, 310),
    (1410, 360),
    (1425, 410),
    (1440, 430),
    (1455, 405),
]


def snap_to_ink(pts: list[tuple[float, float]], dist: np.ndarray, max_r: int = 40) -> list[tuple[float, float]]:
    """Pull each waypoint onto the medial ridge (highest distance nearby)."""
    h, w = dist.shape
    out: list[tuple[float, float]] = []
    for x, y in pts:
        xi, yi = int(round(x)), int(round(y))
        best = (xi, yi)
        best_v = -1.0
        for yy in range(max(0, yi - max_r), min(h, yi + max_r + 1)):
            for xx in range(max(0, xi - max_r), min(w, xi + max_r + 1)):
                if (xx - xi) ** 2 + (yy - yi) ** 2 > max_r * max_r:
                    continue
                v = float(dist[yy, xx])
                if v > best_v:
                    best_v = v
                    best = (xx, yy)
        out.append((float(best[0]), float(best[1])))
    return out


def fit_spline(pts: list[tuple[float, float]], n_out: int = 360) -> list[tuple[float, float]]:
    cleaned: list[tuple[float, float]] = [pts[0]]
    for p in pts[1:]:
        if (p[0] - cleaned[-1][0]) ** 2 + (p[1] - cleaned[-1][1]) ** 2 > 4.0:
            cleaned.append(p)
    if len(cleaned) < 4:
        return cleaned
    arr = np.asarray(cleaned, dtype=np.float64).T
    try:
        tck, _ = splprep([arr[0], arr[1]], s=max(12.0, len(cleaned) * 0.35), k=3)
        u = np.linspace(0, 1, n_out)
        x, y = splev(u, tck)
        return list(zip(x.tolist(), y.tolist()))
    except Exception:
        # Fallback: densify polyline
        out: list[tuple[float, float]] = []
        for i in range(1, len(cleaned)):
            x0, y0 = cleaned[i - 1]
            x1, y1 = cleaned[i]
            steps = max(2, int(np.hypot(x1 - x0, y1 - y0) / 6))
            for k in range(steps):
                t = k / steps
                out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
        out.append(cleaned[-1])
        return out


def path_length(pts: list[tuple[float, float]]) -> float:
    total = 0.0
    for i in range(1, len(pts)):
        total += ((pts[i][0] - pts[i - 1][0]) ** 2 + (pts[i][1] - pts[i - 1][1]) ** 2) ** 0.5
    return total


def densify(points: list[tuple[float, float]], step: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    pts: list[tuple[float, float]] = [points[0]]
    for i in range(1, len(points)):
        x0, y0 = points[i - 1]
        x1, y1 = points[i]
        dist = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        n = max(1, int(dist / step))
        for k in range(1, n + 1):
            t = k / n
            pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    arr = np.asarray(pts, dtype=np.float64)
    seglen = np.sqrt(((np.diff(arr, axis=0)) ** 2).sum(axis=1))
    cum = np.concatenate([[0.0], np.cumsum(seglen)])
    return arr, cum


def first_touch_order(
    ink: np.ndarray, path_pts: np.ndarray, cum: np.ndarray, radius: float
) -> np.ndarray:
    h, w = ink.shape
    order = np.zeros((h, w), dtype=np.float64)
    touched = np.zeros((h, w), dtype=bool)
    r2 = radius * radius
    rad_i = int(np.ceil(radius)) + 1
    last_s = -1e9
    for i in range(len(path_pts)):
        if cum[i] - last_s < 1.1 and i != len(path_pts) - 1:
            continue
        last_s = cum[i]
        x, y = float(path_pts[i, 0]), float(path_pts[i, 1])
        x_i, y_i = int(round(x)), int(round(y))
        x0, x1 = max(0, x_i - rad_i), min(w, x_i + rad_i + 1)
        y0, y1 = max(0, y_i - rad_i), min(h, y_i + rad_i + 1)
        if x0 >= x1 or y0 >= y1:
            continue
        ys = np.arange(y0, y1)[:, None]
        xs = np.arange(x0, x1)[None, :]
        disk = (xs - x) ** 2 + (ys - y) ** 2 <= r2
        region = ink[y0:y1, x0:x1] & disk & ~touched[y0:y1, x0:x1]
        if not region.any():
            continue
        touched[y0:y1, x0:x1][region] = True
        order[y0:y1, x0:x1][region] = cum[i]

    missed = ink & ~touched
    if missed.any():
        ys, xs = np.where(missed)
        _, idxs = cKDTree(path_pts).query(np.column_stack([xs, ys]), k=1, workers=-1)
        order[ys, xs] = cum[idxs]
    print(
        "stamped",
        int(touched.sum()),
        "fallback",
        int(missed.sum()),
        f"({100 * missed.sum() / max(1, int(ink.sum())):.1f}%)",
        "radius",
        round(radius, 1),
    )
    return order


def main() -> None:
    im = Image.open(SIG).convert("RGBA")
    arr = np.array(im)
    ink = ndimage.binary_closing(arr[:, :, 3] > 40, iterations=1)
    h, w = ink.shape
    dist = ndimage.distance_transform_edt(ink)

    snapped = snap_to_ink(WAYPOINTS, dist, max_r=36)
    pts = fit_spline(snapped, n_out=400)
    # keep spline on ink
    pts = [
        (x, y)
        for x, y in pts
        if 0 <= int(x) < w and 0 <= int(y) < h and dist[int(y), int(x)] >= 0.5
    ]
    # if filtering removed too much, fall back
    if len(pts) < 50:
        pts = fit_spline(snapped, n_out=400)

    length = path_length(pts)
    flat: list[float] = []
    for x, y in pts:
        flat.extend([round(x, 1), round(y, 1)])
    OUT_PATH.write_text(
        json.dumps({"width": w, "height": h, "length": round(length, 2), "points": flat}, separators=(",", ":")),
        encoding="utf-8",
    )

    path_pts, cum = densify(pts, step=1.0)
    # Cover marker width from centerline
    radius = float(np.percentile(dist[ink], 96) * 1.15)
    radius = max(radius, 62.0)

    order_f = first_touch_order(ink, path_pts, cum, radius)
    total = float(cum[-1]) or 1.0
    order_u8 = np.zeros((h, w), dtype=np.uint8)
    valid = ink
    norm = np.clip(order_f[valid] / total, 0.0, 1.0)
    order_u8[valid] = np.clip(np.ceil(norm * 254.0) + 1, 1, 255).astype(np.uint8)
    Image.fromarray(order_u8, mode="L").save(OUT_ORDER)

    dbg = Image.fromarray(arr.copy())
    draw = ImageDraw.Draw(dbg)
    for i in range(1, len(pts)):
        draw.line([pts[i - 1], pts[i]], fill=(0, 220, 255, 255), width=4)
    for x, y in snapped:
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 60, 60, 255))
    dbg.save(OUT_DEBUG)

    for p in (0.25, 0.45, 0.65, 0.85, 0.89, 0.93, 1.0):
        thr = int(round(p * 255))
        out = np.zeros_like(arr)
        m = (order_u8 > 0) & (order_u8 <= thr)
        out[m] = arr[m]
        Image.fromarray(out).save(ROOT / f"_stage_{int(p * 100)}.png")

    for i in range(10):
        lo = 1 + i * 25.4
        hi = 1 + (i + 1) * 25.4
        c = int(((order_u8 >= lo) & (order_u8 < hi) & valid).sum())
        print(f"{i*10}-{(i+1)*10}% {c}")
    band = (order_u8 >= 227) & (order_u8 < 237)
    end = order_u8 >= 237
    print("pts", len(pts), "len", round(length, 1), "89-93", int(band.sum()), ">=93%", int(end.sum()))
    if end.any():
        ys, xs = np.where(end)
        print("end x", int(xs.min()), int(xs.max()), "y", int(ys.min()), int(ys.max()))


if __name__ == "__main__":
    main()
