import base64
import json
from typing import Any, Dict, List, Optional
import numpy as np
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from app.processor import compute_change_detection, compute_ndvi_stats, process_geotiff_bytes, validate_crs
from app.stac_and_canopy import fetch_stac_ndvi_overlay, scan_canopy_height

app = FastAPI(title="RITAM Raster Processing Service", version="1.0.0")


class NdviProcessRequest(BaseModel):
    crs: str = "EPSG:4326"
    nodata_value: Optional[float] = None
    red_band: List[List[float]]
    nir_band: List[List[float]]
    scl_band: Optional[List[List[int]]] = None
    boundary_geojson: Optional[Dict[str, Any]] = None
    bbox: Optional[List[float]] = None


@app.get("/health")
def health():
    return {"status": "UP", "service": "ritam-raster-service"}


@app.post("/process/ndvi")
def process_ndvi(req: NdviProcessRequest) -> Dict[str, Any]:
    try:
        crs = validate_crs(req.crs)
        red = np.array(req.red_band, dtype=np.float64)
        nir = np.array(req.nir_band, dtype=np.float64)
        scl = np.array(req.scl_band, dtype=np.int32) if req.scl_band is not None else None
        stats = compute_ndvi_stats(
            red, nir, scl, req.nodata_value, req.boundary_geojson, req.bbox
        )
        stats["crs"] = crs
        return stats
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/stac/ndvi")
def stac_ndvi(
    lat: float,
    lon: float,
    radius_m: float = 2000.0,
    max_cloud_cover: float = 20.0,
    days_back: int = 120,
    target_date: Optional[str] = None,
) -> Dict[str, Any]:
    try:
        return fetch_stac_ndvi_overlay(lat, lon, radius_m, max_cloud_cover, days_back, target_date)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"STAC NDVI request failed: {type(exc).__name__}")


@app.get("/canopy/scan")
def canopy_scan(lat: float, lon: float, radius_m: float = 500.0, min_h: float = 3.0) -> Dict[str, Any]:
    try:
        return scan_canopy_height(lat, lon, radius_m=radius_m, min_h=min_h)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Canopy scan failed: {type(exc).__name__}")


@app.post("/process/geotiff")
async def process_geotiff(
    file: UploadFile = File(...),
    boundary_geojson: Optional[str] = Form(default=None),
) -> Dict[str, Any]:
    try:
        raw = await file.read()
        boundary = json.loads(boundary_geojson) if boundary_geojson else None
        stats = process_geotiff_bytes(raw, boundary_geojson=boundary)
        return stats
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/stac/ndvi")
def stac_ndvi(
    lat: float,
    lon: float,
    radius_m: float = 2000.0,
    max_cloud_cover: float = 20.0,
    days_back: int = 120,
    target_date: Optional[str] = None,
) -> Dict[str, Any]:
    try:
        return fetch_stac_ndvi_overlay(lat, lon, radius_m, max_cloud_cover, days_back, target_date)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"STAC NDVI request failed: {type(exc).__name__}")


@app.get("/canopy/scan")
def canopy_scan(lat: float, lon: float, radius_m: float = 500.0, min_h: float = 3.0) -> Dict[str, Any]:
    try:
        return scan_canopy_height(lat, lon, radius_m=radius_m, min_h=min_h)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Canopy scan failed: {type(exc).__name__}")


@app.post("/process/change-detection")
async def process_change_detection(
    baseline_file: UploadFile = File(...),
    current_file: UploadFile = File(...),
    decline_threshold: float = Form(default=-0.15),
    gain_threshold: float = Form(default=0.15),
    boundary_geojson: Optional[str] = Form(default=None),
) -> Dict[str, Any]:
    try:
        base_raw = await baseline_file.read()
        curr_raw = await current_file.read()
        boundary = json.loads(boundary_geojson) if boundary_geojson else None
        return compute_change_detection(
            baseline_bytes=base_raw,
            current_bytes=curr_raw,
            decline_threshold=decline_threshold,
            gain_threshold=gain_threshold,
            boundary_geojson=boundary,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/stac/ndvi")
def stac_ndvi(
    lat: float,
    lon: float,
    radius_m: float = 2000.0,
    max_cloud_cover: float = 20.0,
    days_back: int = 120,
    target_date: Optional[str] = None,
) -> Dict[str, Any]:
    try:
        return fetch_stac_ndvi_overlay(lat, lon, radius_m, max_cloud_cover, days_back, target_date)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"STAC NDVI request failed: {type(exc).__name__}")


@app.get("/canopy/scan")
def canopy_scan(lat: float, lon: float, radius_m: float = 500.0, min_h: float = 3.0) -> Dict[str, Any]:
    try:
        return scan_canopy_height(lat, lon, radius_m=radius_m, min_h=min_h)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Canopy scan failed: {type(exc).__name__}")
