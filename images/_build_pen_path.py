"""Build a writing-order centerline that covers Ben's signature for pen-tip drawing."""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.morphology import skeletonize

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "ben-signature-lime@4x.png"
OUT_SVG = ROOT / "ben-signature-pen.svg"


def rdp(points: list[tuple[float, float]], epsilon: float) -> list[tuple[float, float]]:
    if len(points) < 3:
        return points
    start, end = points[0], points[-1]
    ex, ey = end[0] - start[0], end[1] - start[1]
    denom = (ex * ex + ey * ey) ** 0.5 or 1.0
    max_d, idx = -1.0, -1
    for i in range(1, len(points) - 1):
        px, py = points[i]
        d = abs(ey * px - ex * py + end[0] * start[1] - end[1] * start[0]) / denom
        if d > max_d:
            max_d, idx = d, i
    if max_d > epsilon:
        left = rdp(points[: idx + 1], epsilon)
        right = rdp(points[idx:], epsilon)
        return left[:-1] + right
    return [start, end]


def smooth(pts: list[tuple[float, float]], passes: int = 2) -> list[tuple[float, float]]:
    if len(pts) < 3:
        return pts
    out = pts
    for _ in range(passes):
        nxt = [out[0]]
        for i in range(1, len(out) - 1):
            x = (out[i - 1][0] + out[i][0] * 2 + out[i + 1][0]) / 4
            y = (out[i - 1][1] + out[i][1] * 2 + out[i + 1][1]) / 4
            nxt.append((x, y))
        nxt.append(out[-1])
        out = nxt
    return out


def path_length(pts: list[tuple[float, float]]) -> float:
    total = 0.0
    for i in range(1, len(pts)):
        dx = pts[i][0] - pts[i - 1][0]
        dy = pts[i][1] - pts[i - 1][1]
        total += (dx * dx + dy * dy) ** 0.5
    return total


def to_d(pts: list[tuple[float, float]]) -> str:
    if not pts:
        return ""
    parts = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
    for x, y in pts[1:]:
        parts.append(f"L{x:.1f},{y:.1f}")
    return "".join(parts)


def build_graph(skel: np.ndarray) -> dict[tuple[int, int], list[tuple[int, int]]]:
    ys, xs = np.where(skel)
    nodes = set(zip(ys.tolist(), xs.tolist()))
    g: dict[tuple[int, int], list[tuple[int, int]]] = {n: [] for n in nodes}
    for y, x in nodes:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                n = (y + dy, x + dx)
                if n in nodes:
                    g[(y, x)].append(n)
    return g


def shortest(
    g: dict[tuple[int, int], list[tuple[int, int]]],
    src: tuple[int, int],
    dst: tuple[int, int],
) -> list[tuple[int, int]]:
    if src == dst:
        return [src]
    parent: dict[tuple[int, int], tuple[int, int] | None] = {src: None}
    q: deque[tuple[int, int]] = deque([src])
    found = False
    while q:
        u = q.popleft()
        for v in g[u]:
            if v in parent:
                continue
            parent[v] = u
            if v == dst:
                found = True
                q.clear()
                break
            q.append(v)
    if not found:
        return [src]
    chain: list[tuple[int, int]] = []
    cur: tuple[int, int] | None = dst
    while cur is not None:
        chain.append(cur)
        cur = parent[cur]
    chain.reverse()
    return chain


def walk(
    g: dict[tuple[int, int], list[tuple[int, int]]],
    start: tuple[int, int],
    prefer_right: bool = True,
    block: set[tuple[int, int]] | None = None,
) -> list[tuple[int, int]]:
    """Greedy unvisited walk."""
    block = block or set()
    path = [start]
    visited = {start} | block
    cur = start
    prev: tuple[int, int] | None = None
    while True:
        nbrs = [n for n in g[cur] if n not in visited]
        if not nbrs:
            break
        if prev is None:
            nxt = max(
                nbrs,
                key=lambda n: (
                    (n[1] - cur[1]) if prefer_right else (cur[1] - n[1]),
                    abs(n[0] - cur[0]),
                ),
            )
        else:
            vx, vy = cur[1] - prev[1], cur[0] - prev[0]

            def score(n: tuple[int, int]) -> float:
                dx, dy = n[1] - cur[1], n[0] - cur[0]
                return dx * vx + dy * vy

            nxt = max(nbrs, key=score)
        path.append(nxt)
        visited.add(nxt)
        prev, cur = cur, nxt
        if len(path) > len(g) + 5:
            break
    return path


def main() -> None:
    im = Image.open(SRC).convert("RGBA")
    arr = np.array(im)
    mask = arr[:, :, 3] > 40
    mask = ndimage.binary_closing(mask, iterations=1)
    h, w = mask.shape

    dist_map = ndimage.distance_transform_edt(mask)
    skel = skeletonize(mask)
    radii = dist_map[skel]
    # Wide enough to cover marker body; final frame still snaps to full PNG
    stroke_w = float(np.percentile(radii[radii > 0], 97) * 3.1)
    stroke_w = max(stroke_w, 48.0)

    g = build_graph(skel)
    ends = [n for n, adj in g.items() if len(adj) == 1]

    # Key waypoints for "Ben" handwriting:
    # 1) top-left of B  2) bottom-left flourish of B  3) rightmost tip of n
    top_left = min(
        [e for e in ends if e[1] < w * 0.35 and e[0] < h * 0.55] or ends,
        key=lambda p: (p[0], p[1]),
    )
    bottom_left = min(
        [e for e in ends if e[1] < w * 0.25 and e[0] > h * 0.55] or ends,
        key=lambda p: (p[1], -p[0]),
    )
    right_tip = max(ends or list(g.keys()), key=lambda p: (p[1], -p[0]))

    # Stage A: from top of B, explore (captures top arch + bowls)
    stage_a = walk(g, top_left, prefer_right=True)
    # Stage B: ensure we reach bottom-left flourish
    if bottom_left not in stage_a:
        bridge = shortest(g, stage_a[-1], bottom_left)
        stage_a = stage_a + bridge[1:]
    # From bottom-left, keep walking unvisited (pulls in leftover B stem)
    visited_a = set(stage_a)
    extra_b = walk(g, bottom_left, prefer_right=True, block=visited_a - {bottom_left})
    # Merge without huge duplicates
    for p in extra_b[1:]:
        if p not in visited_a:
            stage_a.append(p)
            visited_a.add(p)

    # Stage C: continue to the right tip of n
    if right_tip not in stage_a:
        # walk from current end preferring right, then bridge
        stage_c = walk(g, stage_a[-1], prefer_right=True, block=set(stage_a[:-1]))
        for p in stage_c[1:]:
            if p not in visited_a:
                stage_a.append(p)
                visited_a.add(p)
        if right_tip not in stage_a:
            bridge = shortest(g, stage_a[-1], right_tip)
            for p in bridge[1:]:
                stage_a.append(p)

    route = stage_a
    pts = [(float(x), float(y)) for y, x in route]
    pts = smooth(pts, passes=2)
    pts = pts[::2]
    pts = rdp(pts, epsilon=1.2)
    length = path_length(pts)
    d = to_d(pts)

    tip_r = max(10.0, stroke_w * 0.17)
    lime = "#d2ff00"
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" height="100%" fill="none"
     data-length="{length:.2f}" data-stroke="{stroke_w:.2f}">
  <defs>
    <filter id="penGlow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <mask id="penMask" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">
      <rect width="{w}" height="{h}" fill="#000"/>
      <path id="penPath" fill="none" stroke="#fff" stroke-width="{stroke_w:.2f}"
            stroke-linecap="round" stroke-linejoin="round"
            stroke-dasharray="{length:.2f}" stroke-dashoffset="{length:.2f}"
            d="{d}"/>
    </mask>
  </defs>
  <!-- Drawing layer (pen mask) -->
  <image class="sig-draw" href="/images/ben-signature-lime@4x.png" width="{w}" height="{h}"
         mask="url(#penMask)"/>
  <!-- Final layer: exact signature (fades in at end so result is never clipped) -->
  <image class="sig-final" href="/images/ben-signature-lime@4x.png" width="{w}" height="{h}"
         opacity="0"/>
  <g id="penTip" opacity="0" filter="url(#penGlow)">
    <circle r="{tip_r * 1.55:.2f}" fill="{lime}" fill-opacity="0.28"
            cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}"/>
    <circle r="{tip_r:.2f}" fill="{lime}"
            cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}"/>
  </g>
</svg>
'''
    OUT_SVG.write_text(svg, encoding="utf-8")

    # Coverage check
    from PIL import ImageDraw

    mimg = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(mimg)
    dr.line(pts, fill=255, width=int(round(stroke_w)), joint="curve")
    rr = int(round(stroke_w / 2))
    for x, y in (pts[0], pts[-1]):
        dr.ellipse((x - rr, y - rr, x + rr, y + rr), fill=255)
    ma = np.array(mimg)
    ink = arr[:, :, 3] > 40
    missing = int((ink & (ma == 0)).sum())
    print(
        "waypoints",
        (top_left[1], top_left[0]),
        (bottom_left[1], bottom_left[0]),
        (right_tip[1], right_tip[0]),
    )
    print(
        "pts",
        len(pts),
        "len",
        round(length, 1),
        "stroke",
        round(stroke_w, 1),
        "missing_pct",
        round(100 * missing / max(1, int(ink.sum())), 1),
    )


if __name__ == "__main__":
    main()
