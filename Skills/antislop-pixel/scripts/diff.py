"""Compare a reference screenshot with a rendered one, as numbers.

Usage:
  python scripts/diff.py ref.png out.png [--masks masks.json] [--grid 6x4] [--tol 12] [--target 1.0] [--scale 1.0] [--png diff.png] [--fail-exit] [--window 16] [--ssim]

masks.json (device px): [{"name": "logo", "x": 20, "y": 12, "w": 120, "h": 32}, ...]
A pixel is a mismatch when |dR|+|dG|+|dB| > --tol (L1 RGB, 0..765; --tol 12 allows ~4 per channel).
This is a per-pixel color distance, not an image percentage; --target is the share of non-masked pixels.
Same two-number split as pixelmatch/Playwright (per-pixel threshold + per-image budget), simpler metric.
Full-scale masked mismatch decides PASS/FAIL; --scale 0.5 is diagnostic only.
--window N and --ssim are diagnostics: a windowed count separates scattered AA noise from a
compact regression, and SSIM's mean hides small text changes (read its worst window).
"""
import argparse
import json
import pathlib
import sys

import numpy as np
from PIL import Image


def window_sums(values, size):
    """Sum of every NxN window via an integral image."""
    H, W = values.shape
    n = max(1, min(size, H, W))
    integ = np.pad(values.astype(np.float64).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    return integ[n:, n:] - integ[:-n, n:] - integ[n:, :-n] + integ[:-n, :-n], n


def worst_window(bad_keep, size):
    """Highest mismatch count in any NxN window (pixelmatch windowSize-style)."""
    sums, n = window_sums(bad_keep, size)
    y, x = np.unravel_index(int(np.argmax(sums)), sums.shape)
    return int(sums[y, x]), int(x), int(y), n


def ssim_scores(ref_arr, out_arr, win=11):
    """Mean and worst-window SSIM (luminance, uniform window; no SciPy needed)."""
    luma = np.array([0.299, 0.587, 0.114])
    x = ref_arr.astype(np.float64) @ luma
    y = out_arr.astype(np.float64) @ luma
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    mx, n = window_sums(x, win)
    my, _ = window_sums(y, win)
    mx, my = mx / (n * n), my / (n * n)
    sxx = window_sums(x * x, win)[0] / (n * n) - mx * mx
    syy = window_sums(y * y, win)[0] / (n * n) - my * my
    sxy = window_sums(x * y, win)[0] / (n * n) - mx * my
    smap = ((2 * mx * my + c1) * (2 * sxy + c2)) / (
        (mx * mx + my * my + c1) * (sxx + syy + c2)
    )
    return float(smap.mean()), float(smap.min())


ap = argparse.ArgumentParser()
ap.add_argument("ref")
ap.add_argument("out")
ap.add_argument("--masks")
ap.add_argument("--grid", default="6x4", help="ROWSxCOLS")
ap.add_argument("--tol", type=int, default=12)
ap.add_argument("--target", type=float, default=1.0, help="pass when masked mismatch <= this %%")
ap.add_argument("--scale", type=float, default=1.0, help="downsample factor; full scale (1.0) decides the gate")
ap.add_argument("--png")
ap.add_argument("--fail-exit", action="store_true", help="exit 1 when diff exceeds --target")
ap.add_argument("--window", type=int, default=0, help="report the worst NxN window mismatch count (diagnostic)")
ap.add_argument("--ssim", action="store_true", help="report mean and worst-window SSIM (diagnostic)")
a = ap.parse_args()

ref_img = Image.open(a.ref).convert("RGB")
out_img = Image.open(a.out).convert("RGB")
if ref_img.size != out_img.size:
    sys.exit(f"SIZE MISMATCH: reference {ref_img.size[0]}x{ref_img.size[1]} vs render {out_img.size[0]}x{out_img.size[1]}. Fix the canvas (Step 1) first.")

W, H = ref_img.size
keep = np.ones((H, W), dtype=bool)
masks = json.loads(pathlib.Path(a.masks).read_text(encoding="utf-8-sig")) if a.masks else []
for m in masks:
    x0, y0 = max(0, int(m["x"])), max(0, int(m["y"]))
    x1, y1 = min(W, int(m["x"] + m["w"])), min(H, int(m["y"] + m["h"]))
    keep[y0:y1, x0:x1] = False

if a.scale != 1.0:
    sw, sh = max(1, round(W * a.scale)), max(1, round(H * a.scale))
    ref_img = ref_img.resize((sw, sh), Image.BOX)
    out_img = out_img.resize((sw, sh), Image.BOX)
    masked = Image.fromarray(((~keep) * 255).astype(np.uint8)).resize((sw, sh), Image.BOX)
    keep = np.asarray(masked) == 0
    W, H = sw, sh

ref = np.asarray(ref_img, dtype=np.int16)
out = np.asarray(out_img, dtype=np.int16)
bad = np.abs(ref - out).sum(axis=2) > a.tol

raw = bad.mean() * 100
masked_pct = (bad & keep).sum() / max(keep.sum(), 1) * 100
passed = masked_pct <= a.target
print(f"canvas {W}x{H} at scale {a.scale} | raw {raw:.2f}% | masked {masked_pct:.2f}% | masks {len(masks)} ({100 - keep.mean() * 100:.1f}% excluded)")
print("PASS" if passed else f"FAIL (target {a.target}% at scale {a.scale})")

rows, cols = (int(v) for v in a.grid.lower().split("x"))
cells = []
for r in range(rows):
    for c in range(cols):
        y0, y1 = r * H // rows, (r + 1) * H // rows
        x0, x1 = c * W // cols, (c + 1) * W // cols
        k = keep[y0:y1, x0:x1].sum()
        if k:
            cells.append(((bad[y0:y1, x0:x1] & keep[y0:y1, x0:x1]).sum() / k * 100, x0, y0, x1 - x0, y1 - y0))
print("worst cells (mismatch %, box x,y,w,h at scale):")
for pct, x, y, w, h in sorted(cells, reverse=True)[:5]:
    print(f"  {pct:5.2f}%  x={x} y={y} w={w} h={h}")

if a.window:
    count, wx, wy, n = worst_window(bad & keep, a.window)
    print(
        f"worst {n}x{n} window: {count} mismatched px at x={wx} y={wy} "
        "(scattered AA noise never fills one window; a real regression does)"
    )
if a.ssim:
    ssim_mean, ssim_worst = ssim_scores(ref, out)
    print(
        f"SSIM: mean {ssim_mean:.4f} | worst window {ssim_worst:.4f} "
        "(higher is better; the mean hides small text changes, read the worst window)"
    )

if a.png:
    pathlib.Path(a.png).parent.mkdir(parents=True, exist_ok=True)
    shown = (ref * 0.35 + 255 * 0.65).astype(np.uint8)
    shown[bad & keep] = (255, 0, 0)
    Image.fromarray(shown).save(a.png)
    print(f"diff image: {a.png}")

if a.fail_exit and not passed:
    sys.exit(1)
