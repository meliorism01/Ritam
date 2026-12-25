export const MAPTILER_API_KEY = import.meta.env.VITE_MAPTILER_API_KEY;

export const BASEMAP_PROVIDERS = {
  ESRI_SATELLITE: {
    id: 'ESRI_SATELLITE',
    name: 'Satellite (Esri)',
    requiresKey: false,
    tiles: ['https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'],
    tileSize: 256,
    maxzoom: 18,
    attribution: 'Imagery &copy; Esri',
  },
  OSM_STREETS: {
    id: 'OSM_STREETS',
    name: 'Streets (OSM)',
    requiresKey: false,
    tiles: ['https://tile.openstreetmap.org/{z}/{x}/{y}.png'],
    tileSize: 256,
    maxzoom: 19,
    attribution: '&copy; OpenStreetMap contributors',
  },
  ...(MAPTILER_API_KEY
    ? {
        MAPTILER_HYBRID: {
          id: 'MAPTILER_HYBRID',
          name: 'Hybrid (MapTiler)',
          requiresKey: true,
          tiles: [`https://api.maptiler.com/maps/hybrid/{z}/{x}/{y}.jpg?key=${MAPTILER_API_KEY}`],
          tileSize: 512,
          maxzoom: 20,
          attribution: '&copy; MapTiler &copy; OpenStreetMap contributors',
        },
      }
    : {}),
};

export const TERRAIN_DEM_SOURCE = {
  type: 'raster-dem',
  tiles: ['https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{y}/{x}.png'],
  encoding: 'terrarium',
  tileSize: 256,
  maxzoom: 14,
};

export const OPENFREEMAP_VECTOR_URL = 'https://tiles.openfreemap.org/planet';

export const OVERLAY_LAYERS = [
  {
    id: 'projects',
    label: 'Project Boundaries',
    phase: 'Phase 2 · PostGIS',
    provenance: 'COMPLIANCE_DECISION',
    color: '#4ade80',
    defaultVisible: true,
    defaultOpacity: 0.3,
    description: 'Approved EPSG:4326 project cadastre boundaries.',
  },
  {
    id: 'sentinel2',
    label: 'Sentinel-2 NDVI (10m)',
    phase: 'Phase 4 · Satellite',
    provenance: 'RAW_OBSERVATION',
    color: '#22c55e',
    defaultVisible: false,
    defaultOpacity: 0.72,
    description: '10m optical NDVI composite (not for individual crown counting).',
  },
  {
    id: 'changes',
    label: 'Vegetation Change Zones',
    phase: 'Phase 5 · Change',
    provenance: 'AI_PREDICTION',
    color: '#f97316',
    defaultVisible: true,
    defaultOpacity: 0.55,
    description: 'Detected NDVI decline/gain polygons requiring verification.',
  },
  {
    id: 'treeCrowns',
    label: 'Detectree2 Tree Crowns',
    phase: 'Tree Intelligence',
    provenance: 'AI_PREDICTION',
    color: '#10b981',
    defaultVisible: true,
    defaultOpacity: 0.65,
    description: 'Individual tree crown polygons from high-res <=0.25m/px imagery.',
  },
  {
    id: 'treeAnomalies',
    label: 'Tree Change Anomalies',
    phase: 'Tree Intelligence',
    provenance: 'AI_PREDICTION',
    color: '#ef4444',
    defaultVisible: true,
    defaultOpacity: 0.75,
    description: 'Potential crown loss / new growth inside valid co-registered footprint.',
  },
  {
    id: 'inspections',
    label: 'Field Evidence & Inspections',
    phase: 'Phase 7 · Field',
    provenance: 'HUMAN_VERIFIED',
    color: '#38bdf8',
    defaultVisible: true,
    defaultOpacity: 0.9,
    description: 'Geotagged field inspections & SHA-256 verified evidence points.',
  },
  {
    id: 'canopy3d',
    label: 'Canopy Height Peaks (1m CHM)',
    phase: 'Exploratory · 3D',
    provenance: 'AI_PREDICTION',
    color: '#a3e635',
    defaultVisible: false,
    defaultOpacity: 0.85,
    description: 'Meta/WRI 1m global canopy height estimate + Three.js 3D crowns.',
  },
];

// Backward-compatible export for legacy callers
export const MAP_STYLES = {
  SATELLITE: {
    id: 'satellite',
    name: 'Satellite',
    url: BASEMAP_PROVIDERS.ESRI_SATELLITE.tiles[0],
    attribution: BASEMAP_PROVIDERS.ESRI_SATELLITE.attribution,
    maxZoom: 22,
    maxNativeZoom: 18,
  },
  STREETS: {
    id: 'streets-v2',
    name: 'Streets',
    url: BASEMAP_PROVIDERS.OSM_STREETS.tiles[0],
    attribution: BASEMAP_PROVIDERS.OSM_STREETS.attribution,
    maxZoom: 22,
    maxNativeZoom: 19,
  },
};
