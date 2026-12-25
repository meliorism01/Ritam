import React, { useEffect, useMemo, useRef, useState } from 'react';
import maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import * as THREE from 'three';
import { Compass, Layers, Minus, Plus, Satellite, Trees, Mountain } from 'lucide-react';
import { apiClient } from '../api/client';
import {
  BASEMAP_PROVIDERS,
  OPENFREEMAP_VECTOR_URL,
  OVERLAY_LAYERS,
  TERRAIN_DEM_SOURCE,
} from '../services/map/MapLayerConfig';

const INDIA_BOUNDS = [
  [68.0, 6.5],
  [97.5, 35.5],
];

const PROVENANCE_BADGES = {
  RAW_OBSERVATION: { label: 'Raw Satellite', bg: '#0ea5e9' },
  AI_PREDICTION: { label: 'AI Estimate', bg: '#f59e0b' },
  HUMAN_VERIFIED: { label: 'Verified Field', bg: '#10b981' },
  COMPLIANCE_DECISION: { label: 'Approved Record', bg: '#4ade80' },
  BASELINE_SNAPSHOT: { label: 'Baseline', bg: '#a855f7' },
};

function toFeatureCollection(features = []) {
  return { type: 'FeatureCollection', features };
}

function normalizeProjectBoundaryFeature(proj) {
  if (!proj?.boundary) return null;
  const geom = proj.boundary?.type
    ? proj.boundary
    : {
      type: 'Polygon',
      coordinates: [proj.boundary.map(([lat, lng]) => [lng, lat])],
    };
  return {
    type: 'Feature',
    properties: {
      id: proj.id,
      name: proj.name,
      status: proj.status || 'ACTIVE',
      area_hectares: proj.area_hectares || proj.area || 'N/A',
      provenance: 'COMPLIANCE_DECISION',
    },
    geometry: geom,
  };
}

export default function UnifiedMapLibreMap({
  projects = [],
  selectedProject,
  onSelectProject,
  sentinel2OverlayUrl = null,
  sentinel2OverlayBounds = null,
  showSentinel2Overlay = false,
  sentinel2OverlayOpacity = 0.72,
  mode: externalMode,
  setMode: setExternalMode,
}) {
  const containerRef = useRef(null);
  const mapRef = useRef(null);
  const threeTreesRef = useRef([]);
  const projectsRef = useRef(projects);
  projectsRef.current = projects;

  const [internalMode, setInternalMode] = useState('2D');
  const mode = externalMode ?? internalMode;
  const setMode = setExternalMode ?? setInternalMode;

  const [basemap, setBasemap] = useState('ESRI_SATELLITE');
  const [terrainExaggeration, setTerrainExaggeration] = useState(1.4);
  const [showBuildings3D, setShowBuildings3D] = useState(true);
  const [showLayersPanel, setShowLayersPanel] = useState(false);
  const [zoom, setZoom] = useState(5);
  const [mapReady, setMapReady] = useState(false);

  const [layerState, setLayerState] = useState(() =>
    Object.fromEntries(
      OVERLAY_LAYERS.map((l) => [l.id, { visible: l.defaultVisible, opacity: l.defaultOpacity }])
    )
  );

  const [mapContext, setMapContext] = useState(null);
  const [stacNdvi, setStacNdvi] = useState(null);
  const [targetDate, setTargetDate] = useState('');
  const [canopyData, setCanopyData] = useState(null);
  const [loadingOverlay, setLoadingOverlay] = useState('');
  const [overlayError, setOverlayError] = useState('');
  const [selectedFeature, setSelectedFeature] = useState(null);

  // Initialize unified MapLibre GL JS 2D/3D engine once
  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const sources = {
      dem: TERRAIN_DEM_SOURCE,
      openfreemap: { type: 'vector', url: OPENFREEMAP_VECTOR_URL },
      projects: { type: 'geojson', data: toFeatureCollection() },
      changes: { type: 'geojson', data: toFeatureCollection() },
      treeCrowns: { type: 'geojson', data: toFeatureCollection() },
      treeAnomalies: { type: 'geojson', data: toFeatureCollection() },
      inspections: { type: 'geojson', data: toFeatureCollection() },
      canopyPeaks: { type: 'geojson', data: toFeatureCollection() },
    };

    Object.values(BASEMAP_PROVIDERS).forEach((p) => {
      sources[`basemap-${p.id}`] = {
        type: 'raster',
        tiles: p.tiles,
        tileSize: p.tileSize,
        maxzoom: p.maxzoom,
        attribution: p.attribution,
      };
    });

    const layers = Object.values(BASEMAP_PROVIDERS).map((p) => ({
      id: `basemap-${p.id}`,
      type: 'raster',
      source: `basemap-${p.id}`,
      layout: { visibility: p.id === 'ESRI_SATELLITE' ? 'visible' : 'none' },
    }));

    const map = new maplibregl.Map({
      container: containerRef.current,
      center: [78.5, 23.5],
      zoom: 5,
      maxZoom: 21,
      pitch: 0,
      maxPitch: 75,
      style: { version: 8, sources, layers },
    });

    map.addControl(new maplibregl.ScaleControl({ unit: 'metric' }), 'bottom-left');

    map.on('zoomend', () => setZoom(Math.round(map.getZoom() * 10) / 10));

    map.on('error', (e) => {
      const src = e?.sourceId ? ` (${e.sourceId})` : '';
      if (e?.error?.message) {
        setOverlayError(`Map layer error${src}: ${e.error.message}`);
      }
    });

    map.on('load', () => {
      // 3D Extruded Buildings from OpenFreeMap
      map.addLayer({
        id: 'buildings-3d',
        source: 'openfreemap',
        'source-layer': 'building',
        type: 'fill-extrusion',
        minzoom: 14,
        layout: { visibility: 'none' },
        paint: {
          'fill-extrusion-color': '#cbd5e1',
          'fill-extrusion-height': ['coalesce', ['get', 'render_height'], 6],
          'fill-extrusion-base': ['coalesce', ['get', 'render_min_height'], 0],
          'fill-extrusion-opacity': 0.72,
        },
      });

      // Project Boundaries
      map.addLayer({
        id: 'projects-fill',
        type: 'fill',
        source: 'projects',
        paint: { 'fill-color': '#4ade80', 'fill-opacity': 0.22 },
      });
      map.addLayer({
        id: 'projects-line',
        type: 'line',
        source: 'projects',
        paint: { 'line-color': '#86efac', 'line-width': 2 },
      });

      // Phase 5 Change Zones
      map.addLayer({
        id: 'changes-fill',
        type: 'fill',
        source: 'changes',
        paint: { 'fill-color': '#f97316', 'fill-opacity': 0.45 },
      });
      map.addLayer({
        id: 'changes-line',
        type: 'line',
        source: 'changes',
        paint: { 'line-color': '#ea580c', 'line-width': 1.5 },
      });

      // Detectree2 Tree Crowns
      map.addLayer({
        id: 'treeCrowns-fill',
        type: 'fill',
        source: 'treeCrowns',
        paint: { 'fill-color': '#10b981', 'fill-opacity': 0.55 },
      });
      map.addLayer({
        id: 'treeCrowns-line',
        type: 'line',
        source: 'treeCrowns',
        paint: { 'line-color': '#047857', 'line-width': 1.2 },
      });

      // Detectree2 Anomalies
      map.addLayer({
        id: 'treeAnomalies-fill',
        type: 'fill',
        source: 'treeAnomalies',
        paint: { 'fill-color': '#ef4444', 'fill-opacity': 0.6 },
      });

      // Phase 7 Field Inspections
      map.addLayer({
        id: 'inspections-circle',
        type: 'circle',
        source: 'inspections',
        paint: {
          'circle-radius': 6,
          'circle-color': '#38bdf8',
          'circle-stroke-width': 2,
          'circle-stroke-color': '#0f172a',
        },
      });

      // Exploratory Canopy Peaks
      map.addLayer({
        id: 'canopyPeaks-circle',
        type: 'circle',
        source: 'canopyPeaks',
        layout: { visibility: 'none' },
        paint: {
          'circle-radius': 3.5,
          'circle-color': '#a3e635',
          'circle-opacity': 0.85,
        },
      });

      // Three.js Procedural 3D Trees Custom Layer (from Ritam-3d-Rendering)
      let scene;
      let camera;
      let renderer;
      let instMesh;
      let cone;
      let mat;
      const dummy = new THREE.Object3D();
      const MAX_TREES = 1500;
      map.addLayer({
        id: 'threejs-trees-3d',
        type: 'custom',
        renderingMode: '3d',
        onAdd(m, gl) {
          scene = new THREE.Scene();
          camera = new THREE.Camera();
          scene.add(new THREE.HemisphereLight(0xdbeafe, 0x1e293b, 0.9));
          const sun = new THREE.DirectionalLight(0xfffbeb, 1.0);
          sun.position.set(120, -100, 220);
          scene.add(sun);

          cone = new THREE.ConeGeometry(0.45, 1.0, 7);
          cone.rotateX(Math.PI / 2);
          cone.translate(0, 0, 0.5);
          mat = new THREE.MeshStandardMaterial({ color: 0x22c55e, roughness: 0.75 });
          instMesh = new THREE.InstancedMesh(cone, mat, MAX_TREES);
          instMesh.count = 0;
          scene.add(instMesh);

          renderer = new THREE.WebGLRenderer({ canvas: m.getCanvas(), context: gl, antialias: true });
          renderer.autoClear = false;
        },
        onRemove() {
          cone?.dispose();
          mat?.dispose();
          instMesh?.dispose?.();
          renderer?.dispose();
        },
        render(gl, matrix) {
          const pts = threeTreesRef.current;
          if (!instMesh || !pts || pts.length === 0 || m.getPitch() < 10) return;
          const origin = maplibregl.MercatorCoordinate.fromLngLat([pts[0][0], pts[0][1]], 0);
          const scale = origin.meterInMercatorCoordinateUnits();
          const count = Math.min(MAX_TREES, pts.length);
          for (let i = 0; i < count; i += 1) {
            const [lng, lat, h = 8] = pts[i];
            const mc = maplibregl.MercatorCoordinate.fromLngLat([lng, lat], 0);
            const elev = (m.queryTerrainElevation([lng, lat]) || 0) * scale;
            dummy.position.set(mc.x - origin.x, mc.y - origin.y, elev);
            const s = Math.max(3, h) * scale;
            dummy.scale.set(s * 0.7, s * 0.7, s);
            dummy.updateMatrix();
            instMesh.setMatrixAt(i, dummy.matrix);
          }
          instMesh.count = count;
          instMesh.instanceMatrix.needsUpdate = true;

          const world = new THREE.Matrix4()
            .fromArray(matrix)
            .multiply(new THREE.Matrix4().makeTranslation(origin.x, origin.y, origin.z));
          camera.projectionMatrix = world;
          renderer.resetState();
          renderer.render(scene, camera);
        },
      });

      // Click feature inspection across layers
      const inspectLayers = ['projects-fill', 'changes-fill', 'treeCrowns-fill', 'treeAnomalies-fill', 'inspections-circle'];
      map.on('click', inspectLayers, (e) => {
        const feat = e.features?.[0];
        if (!feat) return;
        setSelectedFeature(feat.properties || {});
        if (feat.layer.id === 'projects-fill' && feat.properties?.id) {
          const match = projectsRef.current.find((p) => String(p.id) === String(feat.properties.id));
          if (match) onSelectProject?.(match);
        }
      });

      setMapReady(true);
    });

    mapRef.current = map;
    window.__RITAM_MAPLIBRE__ = map;
    const ro = new ResizeObserver(() => {
      map.resize();
    });
    ro.observe(containerRef.current);
    return () => {
      ro.disconnect();
      map.remove();
      mapRef.current = null;
    };
  }, []);

  // Fetch unified backend map context whenever selectedProject changes
  useEffect(() => {
    let active = true;
    if (!selectedProject?.id) {
      setMapContext(null);
      return undefined;
    }
    apiClient
      .getProjectMapContext(selectedProject.id)
      .then((ctx) => {
        if (active) setMapContext(ctx);
      })
      .catch(() => {
        if (active) setMapContext(null);
      });
    return () => {
      active = false;
    };
  }, [selectedProject?.id]);

  // Update GeoJSON sources from projects + backend mapContext
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;

    const projectFeatures = projects.map(normalizeProjectBoundaryFeature).filter(Boolean);
    map.getSource('projects')?.setData(toFeatureCollection(projectFeatures));

    const changeFeatures = (mapContext?.environmental_changes || [])
      .filter((z) => z.geometry)
      .map((z) => ({ type: 'Feature', properties: { ...z, geometry: undefined }, geometry: z.geometry }));
    map.getSource('changes')?.setData(toFeatureCollection(changeFeatures));

    const crownFeatures = (mapContext?.tree_crowns || [])
      .filter((c) => c.crown_geometry)
      .map((c) => ({ type: 'Feature', properties: { ...c, crown_geometry: undefined, provenance: 'AI_PREDICTION' }, geometry: c.crown_geometry }));
    map.getSource('treeCrowns')?.setData(toFeatureCollection(crownFeatures));

    const anomalyFeatures = (mapContext?.tree_anomalies || [])
      .filter((a) => a.geometry)
      .map((a) => ({ type: 'Feature', properties: { ...a, geometry: undefined }, geometry: a.geometry }));
    map.getSource('treeAnomalies')?.setData(toFeatureCollection(anomalyFeatures));

    const inspFeatures = (mapContext?.field_inspections || [])
      .filter((i) => i.location)
      .map((i) => ({ type: 'Feature', properties: { ...i, location: undefined }, geometry: i.location }));
    map.getSource('inspections')?.setData(toFeatureCollection(inspFeatures));
  }, [projects, mapContext, mapReady]);

  // Update Canopy Height Peaks & Three.js 3D tree buffer
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    const pts = canopyData?.trees || [];
    threeTreesRef.current = pts;
    const features = pts.map(([lng, lat, h]) => ({
      type: 'Feature',
      properties: { height_m: h, provenance: 'AI_PREDICTION' },
      geometry: { type: 'Point', coordinates: [lng, lat] },
    }));
    map.getSource('canopyPeaks')?.setData(toFeatureCollection(features));
    map.triggerRepaint();
  }, [canopyData, mapReady]);

  // Sync 2D <-> 3D camera, terrain exaggeration, and 3D buildings without losing extent/layers
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    if (mode === '3D') {
      map.setTerrain({ source: 'dem', exaggeration: terrainExaggeration });
      map.easeTo({ pitch: 55, duration: 500 });
      map.setLayoutProperty('buildings-3d', 'visibility', showBuildings3D ? 'visible' : 'none');
    } else {
      map.setTerrain(null);
      map.easeTo({ pitch: 0, bearing: 0, duration: 500 });
      map.setLayoutProperty('buildings-3d', 'visibility', 'none');
    }
  }, [mode, terrainExaggeration, showBuildings3D, mapReady]);

  // Switch basemaps
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    Object.values(BASEMAP_PROVIDERS).forEach((p) => {
      if (map.getLayer(`basemap-${p.id}`)) {
        map.setLayoutProperty(`basemap-${p.id}`, 'visibility', p.id === basemap ? 'visible' : 'none');
      }
    });
  }, [basemap, mapReady]);

  // Sync Sentinel-2 Raster Image Overlay (from props OR live STAC NDVI)
  const activeNdvi = useMemo(() => {
    if (showSentinel2Overlay && sentinel2OverlayUrl && sentinel2OverlayBounds) {
      const [[s, w], [n, e]] = sentinel2OverlayBounds;
      return { url: sentinel2OverlayUrl, corners: [[w, n], [e, n], [e, s], [w, s]], date: 'Selected Scene', provenance: 'RAW_OBSERVATION' };
    }
    return stacNdvi;
  }, [showSentinel2Overlay, sentinel2OverlayUrl, sentinel2OverlayBounds, stacNdvi]);

  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    if (map.getLayer('sentinel2-raster')) map.removeLayer('sentinel2-raster');
    if (map.getSource('sentinel2-raster')) map.removeSource('sentinel2-raster');

    const visible = showSentinel2Overlay || layerState.sentinel2?.visible;
    if (activeNdvi?.url && activeNdvi?.corners?.length === 4 && visible) {
      map.addSource('sentinel2-raster', {
        type: 'image',
        url: activeNdvi.url,
        coordinates: activeNdvi.corners,
      });
      map.addLayer(
        {
          id: 'sentinel2-raster',
          type: 'raster',
          source: 'sentinel2-raster',
          paint: { 'raster-opacity': sentinel2OverlayOpacity ?? layerState.sentinel2?.opacity ?? 0.72 },
        },
        'projects-fill'
      );
    }
  }, [activeNdvi, showSentinel2Overlay, sentinel2OverlayOpacity, layerState.sentinel2, mapReady]);

  // Sync overlay layer visibility & opacity
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    const mapping = {
      projects: ['projects-fill', 'projects-line'],
      changes: ['changes-fill', 'changes-line'],
      treeCrowns: ['treeCrowns-fill', 'treeCrowns-line'],
      treeAnomalies: ['treeAnomalies-fill'],
      inspections: ['inspections-circle'],
      canopy3d: ['canopyPeaks-circle'],
    };
    Object.entries(mapping).forEach(([key, layerIds]) => {
      const st = layerState[key];
      if (!st) return;
      layerIds.forEach((id) => {
        if (!map.getLayer(id)) return;
        map.setLayoutProperty(id, 'visibility', st.visible ? 'visible' : 'none');
        if (id.endsWith('-fill')) map.setPaintProperty(id, 'fill-opacity', st.opacity);
      });
    });
  }, [layerState, mapReady]);

  // Fly to selectedProject
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady || !selectedProject) return;
    const feat = normalizeProjectBoundaryFeature(selectedProject);
    if (feat?.geometry) {
      const coords =
        feat.geometry.type === 'MultiPolygon'
          ? feat.geometry.coordinates.flat(2)
          : feat.geometry.coordinates.flat(1);
      if (coords.length > 0) {
        const bounds = coords.reduce((b, c) => b.extend(c), new maplibregl.LngLatBounds(coords[0], coords[0]));
        map.fitBounds(bounds, { padding: 48, maxZoom: 15, duration: 700 });
      }
    }
  }, [selectedProject?.id, mapReady]);

  const handleLoadStacNdvi = async () => {
    if (!selectedProject?.id) return;
    setLoadingOverlay('ndvi');
    setOverlayError('');
    try {
      const data = await apiClient.getProjectStacNdvi(selectedProject.id, { targetDate: targetDate || undefined });
      setStacNdvi(data);
      setLayerState((prev) => ({ ...prev, sentinel2: { ...prev.sentinel2, visible: true } }));
    } catch (err) {
      setOverlayError(err.message || 'STAC NDVI unavailable');
    } finally {
      setLoadingOverlay('');
    }
  };

  const handleLoadCanopy = async () => {
    if (!selectedProject?.id) return;
    setLoadingOverlay('canopy');
    setOverlayError('');
    try {
      const data = await apiClient.getProjectCanopyHeight(selectedProject.id, { radiusM: 500 });
      setCanopyData(data);
      setLayerState((prev) => ({ ...prev, canopy3d: { ...prev.canopy3d, visible: true } }));
    } catch (err) {
      setOverlayError(err.message || 'Canopy scan unavailable');
    } finally {
      setLoadingOverlay('');
    }
  };

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', minHeight: '480px', background: '#0b1220' }}>
      <div ref={containerRef} style={{ position: 'absolute', inset: 0 }} />

      {/* Top-Right Controls: 2D/3D, Basemap, STAC NDVI, Canopy, Layer Manager */}
      <div style={{ position: 'absolute', top: 12, right: 12, zIndex: 20, display: 'flex', gap: 6, flexWrap: 'wrap' }}>
        <button
          type="button"
          onClick={() => setMode(mode === '2D' ? '3D' : '2D')}
          title="Switch 2D / 3D MapLibre Terrain"
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 4,
            padding: '6px 10px',
            borderRadius: 6,
            fontSize: 11,
            fontWeight: 700,
            cursor: 'pointer',
            border: mode === '3D' ? '1px solid #22c55e' : '1px solid rgba(148,163,184,0.35)',
            background: mode === '3D' ? '#22c55e' : 'rgba(12,18,28,0.88)',
            color: mode === '3D' ? '#052e16' : '#f1f5f9',
          }}
        >
          <Mountain size={14} />
          <span>{mode === '3D' ? '3D TERRAIN' : '2D MAP'}</span>
        </button>

        {selectedProject?.id && (
          <>
            <button
              type="button"
              onClick={handleLoadStacNdvi}
              disabled={loadingOverlay === 'ndvi'}
              style={{ display: 'inline-flex', alignItems: 'center', gap: 4, padding: '6px 10px', borderRadius: 6, fontSize: 11, fontWeight: 600, cursor: 'pointer', border: '1px solid rgba(148,163,184,0.35)', background: 'rgba(12,18,28,0.88)', color: '#f1f5f9' }}
            >
              <Satellite size={14} />
              <span>{loadingOverlay === 'ndvi' ? 'Loading NDVI...' : 'Sentinel-2 NDVI'}</span>
            </button>
            <button
              type="button"
              onClick={handleLoadCanopy}
              disabled={loadingOverlay === 'canopy'}
              style={{ display: 'inline-flex', alignItems: 'center', gap: 4, padding: '6px 10px', borderRadius: 6, fontSize: 11, fontWeight: 600, cursor: 'pointer', border: '1px solid rgba(148,163,184,0.35)', background: 'rgba(12,18,28,0.88)', color: '#f1f5f9' }}
            >
              <Trees size={14} />
              <span>{loadingOverlay === 'canopy' ? 'Scanning 1m CHM...' : '1m Canopy 3D'}</span>
            </button>
          </>
        )}

        <button
          type="button"
          onClick={() => setShowLayersPanel((v) => !v)}
          style={{ display: 'inline-flex', alignItems: 'center', gap: 4, padding: '6px 10px', borderRadius: 6, fontSize: 11, fontWeight: 600, cursor: 'pointer', border: '1px solid rgba(148,163,184,0.35)', background: showLayersPanel ? '#334155' : 'rgba(12,18,28,0.88)', color: '#f1f5f9' }}
        >
          <Layers size={14} />
          <span>Layers</span>
        </button>
      </div>

      {/* Bottom-Right Zoom & Fit India Controls */}
      <div style={{ position: 'absolute', bottom: 16, right: 12, zIndex: 20, display: 'flex', flexDirection: 'column', gap: 4 }}>
        <button type="button" onClick={() => mapRef.current?.zoomIn()} aria-label="Zoom in" style={{ padding: 6, borderRadius: 6, border: '1px solid rgba(148,163,184,0.35)', background: 'rgba(12,18,28,0.88)', color: '#f1f5f9', cursor: 'pointer' }}><Plus size={14} /></button>
        <button type="button" onClick={() => mapRef.current?.zoomOut()} aria-label="Zoom out" style={{ padding: 6, borderRadius: 6, border: '1px solid rgba(148,163,184,0.35)', background: 'rgba(12,18,28,0.88)', color: '#f1f5f9', cursor: 'pointer' }}><Minus size={14} /></button>
        <button type="button" onClick={() => mapRef.current?.fitBounds(INDIA_BOUNDS, { padding: 24 })} title="Fit India" style={{ padding: 6, borderRadius: 6, border: '1px solid rgba(148,163,184,0.35)', background: 'rgba(12,18,28,0.88)', color: '#f1f5f9', cursor: 'pointer' }}><Compass size={14} /></button>
        <span style={{ fontSize: 10, textAlign: 'center', color: '#cbd5e1', background: 'rgba(15,23,42,0.85)', padding: '2px 4px', borderRadius: 4 }}>z{zoom}</span>
      </div>

      {/* Centralized Layer Manager & 3D Terrain Drawer */}
      {showLayersPanel && (
        <div style={{ position: 'absolute', top: 52, right: 12, width: 310, maxHeight: '75vh', overflowY: 'auto', zIndex: 25, background: 'rgba(12,18,28,0.94)', color: '#f1f5f9', border: '1px solid rgba(148,163,184,0.28)', borderRadius: 10, padding: 12 }}>
          <div style={{ fontSize: 12, fontWeight: 700, marginBottom: 8 }}>Basemap & 3D Controls</div>
          <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap', marginBottom: 8 }}>
            {Object.values(BASEMAP_PROVIDERS).map((p) => (
              <button
                key={p.id}
                type="button"
                onClick={() => setBasemap(p.id)}
                style={{ fontSize: 11, padding: '4px 8px', borderRadius: 6, border: '1px solid #334155', background: basemap === p.id ? '#22c55e' : '#1e293b', color: basemap === p.id ? '#052e16' : '#e2e8f0', cursor: 'pointer' }}
              >
                {p.name}
              </button>
            ))}
          </div>

          {mode === '3D' && (
            <div style={{ marginBottom: 10, paddingBottom: 8, borderBottom: '1px solid #334155', fontSize: 11 }}>
              <label style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>Terrain Exaggeration</span>
                <span>{terrainExaggeration.toFixed(1)}x</span>
              </label>
              <input type="range" min="0.5" max="3.0" step="0.1" value={terrainExaggeration} onChange={(e) => setTerrainExaggeration(Number(e.target.value))} style={{ width: '100%' }} />
              <label style={{ display: 'flex', alignItems: 'center', gap: 6, marginTop: 4 }}>
                <input type="checkbox" checked={showBuildings3D} onChange={(e) => setShowBuildings3D(e.target.checked)} />
                <span>3D Buildings (OpenFreeMap)</span>
              </label>
            </div>
          )}

          <div style={{ marginBottom: 10, fontSize: 11 }}>
            <label style={{ display: 'block', marginBottom: 2 }}>Sentinel-2 Acquisition Cut-off Date</label>
            <input type="date" value={targetDate} onChange={(e) => setTargetDate(e.target.value)} style={{ width: '100%', padding: 4, background: '#0f172a', color: '#f1f5f9', border: '1px solid #334155', borderRadius: 4 }} />
          </div>

          <div style={{ fontSize: 12, fontWeight: 700, marginBottom: 6 }}>Environmental Intelligence Layers</div>
          {OVERLAY_LAYERS.map((layer) => {
            const st = layerState[layer.id];
            const badge = PROVENANCE_BADGES[layer.provenance];
            return (
              <div key={layer.id} style={{ padding: '6px 0', borderBottom: '1px solid rgba(51,65,85,0.5)', fontSize: 11 }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 6 }}>
                  <label style={{ display: 'flex', alignItems: 'center', gap: 6, cursor: 'pointer' }}>
                    <input
                      type="checkbox"
                      checked={Boolean(st?.visible)}
                      onChange={(e) =>
                        setLayerState((prev) => ({
                          ...prev,
                          [layer.id]: { ...prev[layer.id], visible: e.target.checked },
                        }))
                      }
                    />
                    <span style={{ width: 9, height: 9, borderRadius: 2, background: layer.color, display: 'inline-block' }} />
                    <span>{layer.label}</span>
                  </label>
                  <span style={{ fontSize: 9, padding: '1px 5px', borderRadius: 4, background: badge.bg, color: '#0f172a', fontWeight: 700 }}>
                    {badge.label}
                  </span>
                </div>
                <div style={{ fontSize: 10, color: '#94a3b8', marginTop: 2 }}>{layer.phase} — {layer.description}</div>
                {st?.visible && (
                  <input
                    type="range"
                    min="0.1"
                    max="1"
                    step="0.05"
                    value={st.opacity}
                    onChange={(e) =>
                      setLayerState((prev) => ({
                        ...prev,
                        [layer.id]: { ...prev[layer.id], opacity: Number(e.target.value) },
                      }))
                    }
                    style={{ width: '100%', marginTop: 3 }}
                  />
                )}
              </div>
            );
          })}
        </div>
      )}

      {/* Status / Feature Metadata & Provenance Card */}
      {(stacNdvi || canopyData || selectedFeature || overlayError || mapContext?.risk_assessments?.length > 0) && (
        <div style={{ position: 'absolute', bottom: 48, left: 12, maxWidth: 340, zIndex: 20, background: 'rgba(12,18,28,0.92)', color: '#f1f5f9', border: '1px solid rgba(148,163,184,0.28)', borderRadius: 8, padding: 10, fontSize: 11 }}>
          {overlayError && <div style={{ color: '#fca5a5', marginBottom: 4 }}>{overlayError}</div>}
          {mapContext?.risk_assessments?.[0] && (
            <div style={{ marginBottom: 4 }}>
              <strong>Risk Intelligence:</strong> {mapContext.risk_assessments[0].risk_category} (Score {mapContext.risk_assessments[0].overall_risk_score}) · <span style={{ color: '#fbbf24' }}>AI Estimate</span>
            </div>
          )}
          {stacNdvi && (
            <div style={{ marginBottom: 4 }}>
              <strong>Sentinel-2 NDVI:</strong> {stacNdvi.date} · Cloud {Math.round(stacNdvi.cloud_cover_pct || 0)}% · Mean NDVI {stacNdvi.mean_ndvi}
            </div>
          )}
          {canopyData && (
            <div style={{ marginBottom: 4 }}>
              <strong>1m CHM Estimate:</strong> {canopyData.total} canopy peaks (exploratory AI height estimate)
            </div>
          )}
          {selectedFeature && (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <strong>{selectedFeature.name || selectedFeature.title || selectedFeature.anomaly_type || selectedFeature.zone_type || 'Feature'}</strong>
                <button type="button" onClick={() => setSelectedFeature(null)} style={{ background: 'transparent', border: 'none', color: '#94a3b8', cursor: 'pointer' }}>×</button>
              </div>
              <div style={{ color: '#94a3b8', fontSize: 10 }}>
                Provenance: {selectedFeature.provenance || 'PERSISTED'} {selectedFeature.confidence != null ? `· Conf: ${selectedFeature.confidence}` : ''}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
