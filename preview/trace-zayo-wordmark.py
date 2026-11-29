"""Trace Zayo wordmark PNG into an SVG suitable for Three.js extrusion."""
from __future__ import annotations

import cv2
import numpy as np
from PIL import Image

SRC = r"C:\Users\bbsch\Desktop\lando-noris\images\zayo-wordmark.png"
OUT_SVG = r"C:\Users\bbsch\Desktop\lando-noris\images\zayo-wordmark.svg"
OUT_MASK = r"C:\Users\bbsch\Desktop\lando-noris\images\zayo-wordmark-mask.png"


def contour_to_path(cnt: np.ndarray, eps_ratio: float = 0.0012) -> tuple[str | None, np.ndarray]:
    peri = cv2.arcLength(cnt, True)
    approx = cv2.approxPolyDP(cnt, eps_ratio * peri, True)
    pts = approx.reshape(-1, 2)
    if len(pts) < 3:
        return None, pts
    parts = [f"M{pts[0, 0]:.2f} {pts[0, 1]:.2f}"]
    for x, y in pts[1:]:
        parts.append(f"L{x:.2f} {y:.2f}")
    parts.append("Z")
    return " ".join(parts), pts


def main() -> None:
    im = Image.open(SRC).convert("RGBA")
    arr = np.array(im)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    mask = ((r > 180) & (g > 80) & (g < 200) & (b < 100) & (a > 128)).astype(np.uint8) * 255
    mask2 = ((r > 200) & (g > 100) & (b < 80) & (a > 100)).astype(np.uint8) * 255
    mask = np.maximum(mask, mask2)

    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    cv2.imwrite(OUT_MASK, mask)

    contours, hierarchy = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    h, w = mask.shape
    print("size", w, h, "contours", len(contours), "orange", int(mask.sum() / 255))

    paths: list[tuple[float, int, int, str, int]] = []
    for i, cnt in enumerate(contours):
        area = abs(cv2.contourArea(cnt))
        if area < 80:
            continue
        path, pts = contour_to_path(cnt)
        if not path:
            continue
        parent = int(hierarchy[0][i][3]) if hierarchy is not None else -1
        paths.append((area, parent, i, path, len(pts)))

    for area, parent, i, path, npts in sorted(paths, reverse=True)[:20]:
        print(f"i={i} area={area:.0f} parent={parent} pts={npts}")

    outers = [(i, path, area) for area, parent, i, path, npts in paths if parent < 0]
    holes_by_parent: dict[int, list[str]] = {}
    for area, parent, i, path, npts in paths:
        if parent >= 0:
            holes_by_parent.setdefault(parent, []).append(path)

    parts: list[str] = []
    for i, path, area in outers:
        d = path
        for hp in holes_by_parent.get(i, []):
            d += " " + hp
        parts.append(d)

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="#F58220" fill-rule="evenodd">',
        '  <g id="zayo-wordmark">',
    ]
    for d in parts:
        lines.append(f'    <path d="{d}"/>')
    lines.extend(["  </g>", "</svg>", ""])

    with open(OUT_SVG, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("wrote", OUT_SVG, "paths", len(parts))


if __name__ == "__main__":
    main()
