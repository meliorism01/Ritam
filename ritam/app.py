import base64, os, shutil, tempfile
import numpy as np, rasterio
from rasterio.io import MemoryFile
from rasterio.vrt import WarpedVRT
from pyproj import Transformer
from contextlib import contextmanager
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from rasterio.errors import RasterioError
from shapely import wkt
from shapely.geometry import mapping, box
import detect, canopy, sentinel, math, re, urllib.parse, urllib.request
from fastapi.responses import FileResponse, Response

app = FastAPI(title="RITAM")

@contextmanager
def saved(f: UploadFile):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "upload.tif")
        with open(path, "wb") as t:
            shutil.copyfileobj(f.file, t)
        yield path

def feature(geometry, **props):
    return {"type": "Feature", "geometry": geometry, "properties": props}

@app.post("/api/trees")
def trees(image: UploadFile):
    try:
        with saved(image) as p:
            found = detect.detect_trees(p)
    except (ValueError, RasterioError) as e:
        raise HTTPException(400, str(e))
    return [feature(mapping(box(*bb)), lon=lon, lat=lat, score=sc, m2=m2)
            for lon, lat, sc, m2, bb in found]

@app.post("/api/ortho")
def ortho(image: UploadFile):
    try:
        with saved(image) as p, rasterio.open(p) as src:
            if not src.crs or src.count < 3 or src.dtypes[0] != "uint8":
                raise HTTPException(400, "Need a georeferenced 8-bit RGB GeoTIFF.")
            with WarpedVRT(src, crs="EPSG:3857", nodata=0) as v:
                k = min(1, 4096 / max(v.width, v.height))
                w, h = max(1, int(v.width * k)), max(1, int(v.height * k))
                rgb = v.read([1, 2, 3], out_shape=(3, h, w))
                alpha = v.dataset_mask(out_shape=(h, w))
                to = Transformer.from_crs(v.crs, "EPSG:4326", always_xy=True).transform
                l, btm, r, t = v.bounds
        with MemoryFile() as m:
            with m.open(driver="PNG", width=w, height=h, count=4, dtype="uint8") as out:
                out.write(np.concatenate([rgb, alpha[None]]))
            png = base64.b64encode(m.read()).decode()
    except RasterioError as e:
        raise HTTPException(400, str(e))
    return {"url": "data:image/png;base64," + png,
            "corners": [to(l, t), to(r, t), to(r, btm), to(l, btm)]}

@app.post("/api/change")
def change(before: UploadFile, after: UploadFile):
    try:
        with saved(before) as a, saved(after) as b:
            found = detect.vegetation_loss(a, b)
    except (ValueError, IndexError, RasterioError) as e:
        raise HTTPException(400, str(e))
    return [feature(mapping(wkt.loads(g)), ha=ha) for g, ha in found]

@app.get("/api/scan")
def scan(lat: float, lon: float, radius: float):
    if not (-70 < lat < 70 and -180 <= lon <= 180 and 0 < radius <= 10000):
        raise HTTPException(400, "Choose a radius of up to 10 km.")
    try:
        return canopy.scan(lat, lon, radius)
    except Exception as e:
        import traceback; traceback.print_exc()
        raise HTTPException(502, f"Scan failed: {type(e).__name__}: {e}"[:300])

@app.get("/api/scan.csv")
def scan_csv():
    if not os.path.exists(canopy.CSV):
        raise HTTPException(404, "Scan an area first.")
    return FileResponse(canopy.CSV, filename="trees.csv")

@app.get("/api/ndvi")
def ndvi(lat: float, lon: float, radius: float):
    if not (-80 < lat < 80 and -180 <= lon <= 180 and 0 < radius <= 10000):
        raise HTTPException(400, "Choose a radius of up to 10 km.")
    try:
        return sentinel.ndvi_overlay(lat, lon, radius)
    except LookupError as e:
        raise HTTPException(404, str(e))
    except Exception as e:
        import traceback; traceback.print_exc()
        raise HTTPException(502, f"Sentinel-2 request failed: {type(e).__name__}: {e}"[:300])

app.mount("/", StaticFiles(directory="static", html=True))
