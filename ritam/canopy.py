"""Tree tops from the Meta/WRI 1 m AI canopy height map. Uses the GPU if available."""
import csv, math, os, tempfile
import numpy as np, rasterio, torch
try:
    import certifi; os.environ.setdefault("CURL_CA_BUNDLE", certifi.where())
except ImportError:
    pass
from rasterio.windows import Window, from_bounds
from pyproj import Transformer

BASE = "https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm"
CSV = os.path.join(tempfile.gettempdir(), "ritam_trees.csv")
to_m = Transformer.from_crs(4326, 3857, always_xy=True).transform
to_ll = Transformer.from_crs(3857, 4326, always_xy=True).transform

def quadkey(x, y, z=9):
    half = 20037508.342789244
    tx, ty = int((x + half) / (2 * half) * 2**z), int((half - y) / (2 * half) * 2**z)
    return "".join(str(((tx >> i) & 1) + 2 * ((ty >> i) & 1)) for i in range(z - 1, -1, -1))

def scan(lat, lon, radius, min_h=3):
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    cx, cy = to_m(lon, lat)
    R = radius / math.cos(math.radians(lat))
    keys = {quadkey(cx + i * R, cy + j * R) for i in (-1, 1) for j in (-1, 1)}
    found = []
    for key in keys:
        with rasterio.open(f"/vsicurl/{BASE}/{key}.tif") as ds:
            full = from_bounds(cx - R, cy - R, cx + R, cy + R, ds.transform).round_offsets().round_lengths()
            full = full.intersection(Window(0, 0, ds.width, ds.height))
            for r0 in range(int(full.row_off), int(full.row_off + full.height), 2048):
                for c0 in range(int(full.col_off), int(full.col_off + full.width), 2048):
                    h = min(2048, int(full.row_off + full.height) - r0)
                    w = min(2048, int(full.col_off + full.width) - c0)
                    a = ds.read(1, window=Window(c0 - 3, r0 - 3, w + 6, h + 6), boundless=True, fill_value=0)
                    t = torch.from_numpy(a.astype("float32")).to(dev)
                    t[~((t >= min_h) & (t < 90))] = 0
                    j = t + torch.rand_like(t) * 0.01  # break ties on flat crowns
                    top = torch.nn.functional.max_pool2d(j[None, None], 5, 1, 2)[0, 0]
                    rows, cols = torch.nonzero((j == top) & (t > 0), as_tuple=True)
                    z = t[rows, cols].cpu().numpy()
                    rows, cols = rows.cpu().numpy() - 3, cols.cpu().numpy() - 3
                    core = (rows >= 0) & (rows < h) & (cols >= 0) & (cols < w)
                    x, y = ds.transform * (cols[core] + c0 + 0.5, rows[core] + r0 + 0.5)
                    inside = (x - cx)**2 + (y - cy)**2 <= R * R
                    found.append(np.column_stack([x[inside], y[inside], z[core][inside]]))
    p = np.concatenate(found) if found else np.empty((0, 3))
    lons, lats = to_ll(p[:, 0], p[:, 1])
    with open(CSV, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["x_longitude", "y_latitude", "z_height_m"])
        out.writerows(zip(np.round(lons, 7), np.round(lats, 7), np.round(p[:, 2], 1)))
    near = np.argsort((p[:, 0] - cx)**2 + (p[:, 1] - cy)**2)[:20000]
    trees = [(float(lons[i]), float(lats[i]), float(p[i, 2])) for i in near]
    size = max(100, radius / 10) / math.cos(math.radians(lat))
    ij, counts = np.unique(np.floor((p[:, :2] - [cx, cy]) / size), axis=0, return_counts=True)
    cells = []
    for (i, k), n in zip(ij, counts):
        w, s = to_ll(cx + i * size, cy + k * size)
        e, nn = to_ll(cx + (i + 1) * size, cy + (k + 1) * size)
        cells.append((w, s, e, nn, int(n)))
    hist = np.histogram(p[:, 2], bins=[0, 5, 10, 15, 20, 90])[0].tolist()
    return {"total": len(p), "trees": trees, "cells": cells, "hist": hist, "device": dev}
