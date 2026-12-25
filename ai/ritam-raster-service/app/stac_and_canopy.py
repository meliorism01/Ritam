"""
Element84 Earth Search Sentinel-2 L2A NDVI overlay and Meta/WRI 1 m Canopy Height Map
estimation integrated from Ritam-MapRender with scientific & concurrency fixes:
- Clamps post-offset Sentinel-2 Baseline >= 04.00 reflectance to >= 0.0 and clips NDVI to [-1.0, 1.0].
- Uses in-memory sliding-window local-maxima on Meta/WRI 1 m CHM (no shared global temp CSV).
- Labels outputs explicitly with provenance so satellite/CHM estimates are never conflated with ground-truth crowns.
"""

import base64
import json
import math
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.io import MemoryFile
from rasterio.warp import transform, transform_bounds
from rasterio.windows import Window, bounds as wbounds, from_bounds

try:
    import certifi
    os.environ.setdefault("CURL_CA_BUNDLE", certifi.where())
except ImportError:
    pass

STAC_SEARCH_URL = "https://earth-search.aws.element84.com/v1/search"
CHM_BASE_URL = "https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm"

_TO_3857 = Transformer.from_crs(4326, 3857, always_xy=True).transform
_TO_4326 = Transformer.from_crs(3857, 4326, always_xy=True).transform


def compute_sentinel2_ndvi_from_bands(
    red_raw: np.ndarray,
    nir_raw: np.ndarray,
    processing_baseline: str = "05.00",
) -> Tuple[np.ndarray, np.ndarray, Dict[str, float]]:
    """
    Computes mathematically valid Sentinel-2 NDVI strictly bounded in [-1.0, 1.0].
    Fixes the Ritam-MapRender Baseline >= 04.00 bug where adding -0.1 offset produced
    negative reflectance and caused (nir - red) / maximum(nir + red, 1e-6) to blow up.
    """
    off = -0.1 if str(processing_baseline or "0") >= "04.00" else 0.0
    valid = (red_raw > 0) & (nir_raw > 0) & np.isfinite(red_raw) & np.isfinite(nir_raw)
    rd = np.maximum(red_raw.astype(np.float32) * 1e-4 + off, 0.0)
    nr = np.maximum(nir_raw.astype(np.float32) * 1e-4 + off, 0.0)
    denom = nr + rd
    valid = valid & (denom > 1e-6)
    ndvi = np.where(valid, (nr - rd) / np.where(valid, denom, 1.0), 0.0)
    ndvi = np.clip(ndvi, -1.0, 1.0).astype(np.float32)

    if np.any(valid):
        vals = ndvi[valid]
        stats = {
            "mean": round(float(np.mean(vals)), 4),
            "min": round(float(np.min(vals)), 4),
            "max": round(float(np.max(vals)), 4),
            "valid_pixel_pct": round(float(np.sum(valid) * 100.0 / valid.size), 2),
        }
    else:
        stats = {"mean": 0.0, "min": 0.0, "max": 0.0, "valid_pixel_pct": 0.0}
    return ndvi, valid, stats


def fetch_stac_ndvi_overlay(
    lat: float,
    lon: float,
    radius_m: float = 2000.0,
    max_cloud_cover: float = 20.0,
    days_back: int = 120,
    target_date: Optional[str] = None,
) -> Dict[str, Any]:
    if not (-80.0 < lat < 80.0 and -180.0 <= lon <= 180.0 and 0 < radius_m <= 10000.0):
        raise ValueError("lat must be in (-80, 80), lon in [-180, 180], and radius_m in (0, 10000].")

    dlat = radius_m / 110574.0
    dlon = radius_m / (111320.0 * max(0.1, math.cos(math.radians(lat))))
    bbox = [lon - dlon, lat - dlat, lon + dlon, lat + dlat]

    end_dt = datetime.fromisoformat(target_date).replace(tzinfo=timezone.utc) if target_date else datetime.now(timezone.utc)
    start_dt = end_dt - timedelta(days=days_back)
    body = {
        "collections": ["sentinel-2-l2a"],
        "bbox": bbox,
        "limit": 1,
        "datetime": f"{start_dt:%Y-%m-%d}T00:00:00Z/{end_dt:%Y-%m-%d}T23:59:59Z",
        "query": {"eo:cloud_cover": {"lt": max_cloud_cover}},
        "sortby": [{"field": "properties.datetime", "direction": "desc"}],
    }
    req = urllib.request.Request(STAC_SEARCH_URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        items = json.load(r).get("features", [])
    if not items:
        raise LookupError("No recent cloud-filtered Sentinel-2 L2A scene covers this area.")

    item = items[0]
    props = item["properties"]
    with rasterio.open(item["assets"]["red"]["href"]) as red, rasterio.open(item["assets"]["nir"]["href"]) as nir:
        b = transform_bounds("EPSG:4326", red.crs, *bbox)
        w = from_bounds(*b, red.transform).round_offsets().round_lengths().intersection(Window(0, 0, red.width, red.height))
        if w.width <= 0 or w.height <= 0:
            raise LookupError("Requested area falls outside Sentinel-2 tile footprint.")
        k = min(1.0, 1024.0 / max(w.width, w.height))
        shape = (max(1, int(w.height * k)), max(1, int(w.width * k)))
        rd = red.read(1, window=w, out_shape=shape)
        nr = nir.read(1, window=w, out_shape=shape)
        left, bottom, right, top = wbounds(w, red.transform)
        xs, ys = transform(red.crs, "EPSG:4326", [left, right, right, left], [top, top, bottom, bottom])

    ndvi, valid, stats = compute_sentinel2_ndvi_from_bands(rd, nr, str(props.get("s2:processing_baseline", "0")))
    t = np.clip((ndvi + 0.1) / 0.9, 0.0, 1.0)
    rgba = np.stack([(1.0 - t) * 230.0, 60.0 + t * 170.0, np.full_like(t, 40.0), valid.astype(np.float32) * 255.0]).astype("uint8")

    with MemoryFile() as mem:
        with mem.open(driver="PNG", width=shape[1], height=shape[0], count=4, dtype="uint8") as out:
            out.write(rgba)
        png_b64 = base64.b64encode(mem.read()).decode()

    return {
        "url": "data:image/png;base64," + png_b64,
        "corners": [list(c) for c in zip(xs, ys)],
        "scene_id": item.get("id"),
        "date": str(props.get("datetime", ""))[:10],
        "cloud_cover_pct": float(props.get("eo:cloud_cover", 0.0)),
        "mean_ndvi": stats["mean"],
        "min_ndvi": stats["min"],
        "max_ndvi": stats["max"],
        "valid_pixel_pct": stats["valid_pixel_pct"],
        "source": "ELEMENT84_SENTINEL2_L2A",
        "provenance": "SATELLITE_OBSERVATION_10M",
        "resolution_m": 10.0,
    }


def _quadkey(x: float, y: float, z: int = 9) -> str:
    half = 20037508.342789244
    tx = int((x + half) / (2 * half) * (2 ** z))
    ty = int((half - y) / (2 * half) * (2 ** z))
    return "".join(str(((tx >> i) & 1) + 2 * ((ty >> i) & 1)) for i in range(z - 1, -1, -1))


def detect_chm_local_maxima(chm_tile: np.ndarray, min_h: float = 3.0) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Pure-NumPy 5x5 local-maximum canopy peak detector (zero external torch/scipy dependency)."""
    arr = chm_tile.astype(np.float32)
    valid = (arr >= min_h) & (arr < 90.0) & np.isfinite(arr)
    cleaned = np.where(valid, arr, 0.0)
    rng = np.random.default_rng(42)
    jittered = np.where(valid, cleaned + rng.uniform(0.0, 0.01, size=cleaned.shape).astype(np.float32), 0.0)
    padded = np.pad(jittered, 2, mode="constant", constant_values=0.0)
    windows = np.lib.stride_tricks.sliding_window_view(padded, (5, 5))
    max5 = np.max(windows, axis=(2, 3))
    peaks = (jittered == max5) & valid
    rows, cols = np.nonzero(peaks)
    return rows, cols, cleaned[rows, cols]


def scan_canopy_height(lat: float, lon: float, radius_m: float = 500.0, min_h: float = 3.0) -> Dict[str, Any]:
    if not (-70.0 < lat < 70.0 and -180.0 <= lon <= 180.0 and 0 < radius_m <= 5000.0):
        raise ValueError("lat must be in (-70, 70), lon in [-180, 180], and radius_m in (0, 5000].")

    cx, cy = _TO_3857(lon, lat)
    r_m = radius_m / max(0.1, math.cos(math.radians(lat)))
    keys = {_quadkey(cx + i * r_m, cy + j * r_m) for i in (-1, 1) for j in (-1, 1)}
    found: List[np.ndarray] = []

    for key in keys:
        with rasterio.open(f"/vsicurl/{CHM_BASE_URL}/{key}.tif") as ds:
            full = from_bounds(cx - r_m, cy - r_m, cx + r_m, cy + r_m, ds.transform).round_offsets().round_lengths()
            full = full.intersection(Window(0, 0, ds.width, ds.height))
            if full.width <= 0 or full.height <= 0:
                continue
            for r0 in range(int(full.row_off), int(full.row_off + full.height), 2048):
                for c0 in range(int(full.col_off), int(full.col_off + full.width), 2048):
                    h = min(2048, int(full.row_off + full.height) - r0)
                    w = min(2048, int(full.col_off + full.width) - c0)
                    tile = ds.read(1, window=Window(c0 - 3, r0 - 3, w + 6, h + 6), boundless=True, fill_value=0)
                    rows, cols, heights = detect_chm_local_maxima(tile, min_h=min_h)
                    rows = rows - 3
                    cols = cols - 3
                    core = (rows >= 0) & (rows < h) & (cols >= 0) & (cols < w)
                    xs, ys = ds.transform * (cols[core] + c0 + 0.5, rows[core] + r0 + 0.5)
                    inside = (xs - cx) ** 2 + (ys - cy) ** 2 <= r_m * r_m
                    found.append(np.column_stack([xs[inside], ys[inside], heights[core][inside]]))

    pts = np.concatenate(found) if found else np.empty((0, 3))
    if len(pts) == 0:
        return {
            "total": 0,
            "trees": [],
            "cells": [],
            "hist": [0, 0, 0, 0, 0],
            "source": "META_WRI_1M_CHM",
            "provenance": "AI_CANOPY_HEIGHT_ESTIMATE_1M",
            "disclaimer": "1 m global canopy height local-maxima estimate; not ground-verified individual tree-crown delineation.",
        }

    lons, lats = _TO_4326(pts[:, 0], pts[:, 1])
    near = np.argsort((pts[:, 0] - cx) ** 2 + (pts[:, 1] - cy) ** 2)[:5000]
    trees = [[round(float(lons[i]), 7), round(float(lats[i]), 7), round(float(pts[i, 2]), 2)] for i in near]

    size = max(100.0, radius_m / 10.0) / max(0.1, math.cos(math.radians(lat)))
    ij, counts = np.unique(np.floor((pts[:, :2] - [cx, cy]) / size), axis=0, return_counts=True)
    cells = []
    for (i, k), n in zip(ij, counts):
        w_lon, s_lat = _TO_4326(cx + i * size, cy + k * size)
        e_lon, n_lat = _TO_4326(cx + (i + 1) * size, cy + (k + 1) * size)
        cells.append([round(float(w_lon), 6), round(float(s_lat), 6), round(float(e_lon), 6), round(float(n_lat), 6), int(n)])

    hist = np.histogram(pts[:, 2], bins=[0, 5, 10, 15, 20, 90])[0].tolist()
    return {
        "total": int(len(pts)),
        "trees": trees,
        "cells": cells,
        "hist": hist,
        "source": "META_WRI_1M_CHM",
        "provenance": "AI_CANOPY_HEIGHT_ESTIMATE_1M",
        "disclaimer": "1 m global canopy height local-maxima estimate; not ground-verified individual tree-crown delineation.",
    }
