"""Tree-crown detection (drone/aerial RGB) and NDVI loss detection (Sentinel-2)."""
import numpy as np, rasterio
from rasterio.features import shapes
from rasterio.vrt import WarpedVRT
from pyproj import Transformer, Geod
from shapely.geometry import shape, Polygon
from shapely.ops import transform

GEOD = Geod(ellps="WGS84")
_model = None

def _to_wgs84(crs):
    return Transformer.from_crs(crs, "EPSG:4326", always_xy=True).transform

def detect_trees(path, min_score=0.3):
    global _model
    with rasterio.open(path) as src:
        if not src.crs:
            raise ValueError("Image has no coordinate system. Upload a georeferenced GeoTIFF.")
        tf, project = src.transform, _to_wgs84(src.crs)
    if _model is None:
        from deepforest import main
        _model = main.deepforest()
        _model.load_model("weecology/deepforest-tree")
    boxes = _model.predict_tile(raster_path=path, patch_size=400, patch_overlap=0.25)
    out = []
    for b in ([] if boxes is None else boxes.itertuples()):
        if b.score < min_score:
            continue
        ring = [tf * p for p in ((b.xmin, b.ymin), (b.xmax, b.ymin),
                                 (b.xmax, b.ymax), (b.xmin, b.ymax))]
        crown = transform(project, Polygon(ring))
        c = crown.centroid
        out.append((c.x, c.y, float(b.score), abs(GEOD.geometry_area_perimeter(crown)[0]), crown.bounds))
    return out

def vegetation_loss(before, after, drop=0.2, min_ha=0.05):
    """Both GeoTIFFs: band 1 = red (B04), band 2 = near infrared (B08), cloud-free."""
    def ndvi(ds):
        r, n = ds.read([1, 2], masked=True).astype("float32")
        return (n - r) / np.ma.masked_equal(n + r, 0)
    with rasterio.open(before) as a, rasterio.open(after) as b:
        if not a.crs or not b.crs:
            raise ValueError("Both images need a coordinate system.")
        with WarpedVRT(b, crs=a.crs, transform=a.transform, width=a.width,
                       height=a.height, nodata=b.nodata if b.nodata is not None else 0) as bv:
            lost = ((ndvi(a) - ndvi(bv)) > drop).filled(False).astype("uint8")
        project = _to_wgs84(a.crs)
        out = []
        for geom, _ in shapes(lost, mask=lost == 1, transform=a.transform):
            poly = transform(project, shape(geom))
            ha = abs(GEOD.geometry_area_perimeter(poly)[0]) / 1e4
            if ha >= min_ha:
                out.append((poly.wkt, ha))
        return out
