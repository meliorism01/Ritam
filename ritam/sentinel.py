"""Latest cloud-filtered Sentinel-2 NDVI for a circle, from the free Earth Search catalogue."""
import base64, json, math, urllib.request
from datetime import datetime, timedelta, timezone
import numpy as np, rasterio
from rasterio.io import MemoryFile
from rasterio.warp import transform, transform_bounds
from rasterio.windows import Window, bounds as wbounds, from_bounds

STAC = "https://earth-search.aws.element84.com/v1/search"

def ndvi_overlay(lat, lon, radius):
    dlat, dlon = radius / 110574, radius / (111320 * math.cos(math.radians(lat)))
    bbox = [lon - dlon, lat - dlat, lon + dlon, lat + dlat]
    now = datetime.now(timezone.utc)
    body = {"collections": ["sentinel-2-l2a"], "bbox": bbox, "limit": 1,
            "datetime": f"{now - timedelta(days=120):%Y-%m-%d}T00:00:00Z/{now:%Y-%m-%d}T23:59:59Z",
            "query": {"eo:cloud_cover": {"lt": 20}},
            "sortby": [{"field": "properties.datetime", "direction": "desc"}]}
    req = urllib.request.Request(STAC, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        items = json.load(r)["features"]
    if not items:
        raise LookupError("No recent cloud-free Sentinel-2 image covers this area.")
    item = items[0]
    props = item["properties"]
    with rasterio.open(item["assets"]["red"]["href"]) as red, rasterio.open(item["assets"]["nir"]["href"]) as nir:
        b = transform_bounds("EPSG:4326", red.crs, *bbox)
        w = from_bounds(*b, red.transform).round_offsets().round_lengths().intersection(Window(0, 0, red.width, red.height))
        k = min(1, 1024 / max(w.width, w.height))
        shape = (max(1, int(w.height * k)), max(1, int(w.width * k)))
        rd = red.read(1, window=w, out_shape=shape).astype("float32")
        nr = nir.read(1, window=w, out_shape=shape).astype("float32")
        left, bottom, right, top = wbounds(w, red.transform)
        xs, ys = transform(red.crs, "EPSG:4326", [left, right, right, left], [top, top, bottom, bottom])
    off = -0.1 if str(props.get("s2:processing_baseline", "0")) >= "04.00" else 0
    valid = (rd > 0) & (nr > 0)
    rd, nr = rd * 1e-4 + off, nr * 1e-4 + off
    v = np.where(valid, (nr - rd) / np.maximum(nr + rd, 1e-6), 0)
    t = np.clip((v + 0.1) / 0.9, 0, 1)
    rgba = np.stack([(1 - t) * 230, 60 + t * 170, np.full_like(t, 40), valid * 255]).astype("uint8")
    with MemoryFile() as m:
        with m.open(driver="PNG", width=shape[1], height=shape[0], count=4, dtype="uint8") as out:
            out.write(rgba)
        png = base64.b64encode(m.read()).decode()
    return {"url": "data:image/png;base64," + png, "corners": [list(c) for c in zip(xs, ys)],
            "date": props["datetime"][:10], "cloud": props.get("eo:cloud_cover", 0),
            "mean": float(v[valid].mean()) if valid.any() else 0.0}
