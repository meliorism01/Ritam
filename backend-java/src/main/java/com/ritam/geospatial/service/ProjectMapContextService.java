package com.ritam.geospatial.service;

import com.ritam.baseline.repository.SpatialBaselineRepository;
import com.ritam.change.repository.EnvironmentalChangeZoneRepository;
import com.ritam.common.util.GeoJsonUtil;
import com.ritam.compliance.repository.ComplianceAssessmentRepository;
import com.ritam.digitaltwin.repository.DigitalTwinSnapshotRepository;
import com.ritam.field.repository.FieldInspectionRepository;
import com.ritam.integration.ai.RasterServiceClient;
import com.ritam.project.entity.Project;
import com.ritam.project.service.ProjectService;
import com.ritam.risk.repository.EnvironmentalRiskAssessmentRepository;
import com.ritam.satellite.repository.SatelliteObservationRepository;
import com.ritam.treeverification.service.Detectree2VerificationService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.locationtech.jts.geom.Point;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;

@Slf4j
@Service
@RequiredArgsConstructor
public class ProjectMapContextService {

    private final ProjectService projectService;
    private final SpatialBaselineRepository spatialBaselineRepository;
    private final SatelliteObservationRepository satelliteObservationRepository;
    private final EnvironmentalChangeZoneRepository changeZoneRepository;
    private final EnvironmentalRiskAssessmentRepository riskAssessmentRepository;
    private final FieldInspectionRepository fieldInspectionRepository;
    private final ComplianceAssessmentRepository complianceAssessmentRepository;
    private final DigitalTwinSnapshotRepository digitalTwinSnapshotRepository;
    private final Detectree2VerificationService detectree2VerificationService;
    private final RasterServiceClient rasterServiceClient;

    @Transactional(readOnly = true)
    public Map<String, Object> getUnifiedMapContext(UUID projectId) {
        Project project = projectService.getProjectEntityAuthorized(projectId);

        Map<String, Object> projectSummary = new LinkedHashMap<>();
        projectSummary.put("id", project.getId());
        projectSummary.put("name", project.getName());
        projectSummary.put("status", project.getStatus() != null ? project.getStatus().name() : null);
        projectSummary.put("area_hectares", project.getAreaHectares());
        projectSummary.put("boundary_geojson", GeoJsonUtil.toGeoJson(project.getBoundary()));
        if (project.getBoundary() != null) {
            Point c = project.getBoundary().getCentroid();
            projectSummary.put("centroid", List.of(c.getX(), c.getY()));
        }

        // Phase 3: Spatial Baselines
        var baselines = spatialBaselineRepository.findByProjectIdOrderByCreatedAtDesc(projectId).stream()
                .limit(5)
                .map(b -> {
                    Map<String, Object> m = new LinkedHashMap<>();
                    m.put("id", b.getId());
                    m.put("status", b.getStatus());
                    m.put("quality_flag", b.getQualityFlag());
                    m.put("period_start", b.getBaselinePeriodStart() != null ? b.getBaselinePeriodStart().toString() : null);
                    m.put("period_end", b.getBaselinePeriodEnd() != null ? b.getBaselinePeriodEnd().toString() : null);
                    m.put("provenance", "BASELINE_SNAPSHOT");
                    return m;
                }).toList();

        // Phase 4: Satellite Observations
        var observations = satelliteObservationRepository.findByProjectIdOrderByAcquisitionDateDesc(projectId).stream()
                .limit(10)
                .map(o -> {
                    Map<String, Object> m = new LinkedHashMap<>();
                    m.put("id", o.getId());
                    m.put("mission", o.getMission() != null ? o.getMission().name() : null);
                    m.put("scene_id", o.getSceneId());
                    m.put("acquisition_date", o.getAcquisitionDate() != null ? o.getAcquisitionDate().toString() : null);
                    m.put("cloud_cover_pct", o.getCloudCoverPct() != null ? o.getCloudCoverPct() : 0.0);
                    m.put("spatial_resolution_m", o.getSpatialResolutionM());
                    m.put("availability_status", o.getAvailabilityStatus());
                    m.put("provenance", "RAW_OBSERVATION");
                    return m;
                }).toList();

        // Phase 5: Change Zones
        var changeZones = changeZoneRepository.findByProjectIdOrderByCreatedAtDesc(projectId).stream()
                .limit(50)
                .map(z -> {
                    Map<String, Object> m = new LinkedHashMap<>();
                    m.put("id", z.getId());
                    m.put("zone_type", z.getZoneType());
                    m.put("classification", z.getScientificClassification());
                    m.put("severity", z.getSeverity());
                    m.put("mean_ndvi_delta", z.getMeanNdviDelta());
                    m.put("estimated_area_ha", z.getEstimatedAreaHa());
                    m.put("geometry", GeoJsonUtil.toGeoJson(z.getGeometry()));
                    m.put("provenance", "AI_PREDICTION");
                    return m;
                }).toList();

        // Phase 6: Risk Assessments
        var risks = riskAssessmentRepository.findByProjectIdOrderByCreatedAtDesc(projectId).stream()
                .limit(5)
                .map(r -> {
                    Map<String, Object> m = new LinkedHashMap<>();
                    m.put("id", r.getId());
                    m.put("overall_risk_score", r.getOverallRiskScore());
                    m.put("risk_category", r.getRiskCategory());
                    m.put("high_risk_obligations", r.getHighRiskObligations());
                    m.put("status", r.getStatus());
                    m.put("provenance", "AI_PREDICTION");
                    return m;
                }).toList();

        // Phase 7: Field Inspections
        var inspections = fieldInspectionRepository.findByProjectIdOrderByCreatedAtDesc(projectId).stream()
                .limit(50)
                .map(i -> {
                    Map<String, Object> m = new LinkedHashMap<>();
                    m.put("id", i.getId());
                    m.put("title", i.getTitle());
                    m.put("status", i.getStatus());
                    m.put("severity", i.getSeverity());
                    m.put("location", GeoJsonUtil.toGeoJson(i.getTargetLocation()));
                    m.put("provenance", "HUMAN_VERIFIED");
                    return m;
                }).toList();

        // Phase 8: Compliance
        var compliance = complianceAssessmentRepository.findByProjectIdOrderByCreatedAtDesc(projectId).stream()
                .limit(5)
                .map(c -> {
                    Map<String, Object> m = new LinkedHashMap<>();
                    m.put("id", c.getId());
                    m.put("overall_status", c.getOverallStatus());
                    m.put("decision_status", c.getDecisionStatus());
                    m.put("total_obligations", c.getTotalObligations());
                    m.put("compliant_count", c.getCompliantCount());
                    m.put("non_compliant_count", c.getNonCompliantCount());
                    m.put("provenance", "COMPLIANCE_DECISION");
                    return m;
                }).toList();

        // Detectree2 Tree Crowns (latest run) & Anomalies & Comparisons
        var runs = detectree2VerificationService.listRuns(projectId);
        List<Map<String, Object>> treeCrowns = runs.isEmpty()
                ? List.of()
                : detectree2VerificationService.listRunCrownsGeoJson(projectId, runs.get(0).getId());
        var treeAnomalies = detectree2VerificationService.listAnomalies(projectId).stream()
                .limit(50)
                .map(a -> {
                    Map<String, Object> m = new LinkedHashMap<>();
                    m.put("id", a.getId());
                    m.put("anomaly_type", a.getAnomalyType());
                    m.put("severity", a.getSeverity());
                    m.put("confidence", a.getConfidence());
                    m.put("affected_count", a.getAffectedCount());
                    m.put("verification_status", a.getVerificationStatus());
                    m.put("geometry", GeoJsonUtil.toGeoJson(a.getChangeGeometry()));
                    m.put("provenance", "PENDING_REVIEW".equals(a.getVerificationStatus()) ? "AI_PREDICTION" : "HUMAN_VERIFIED");
                    return m;
                }).toList();
        var treeComparisons = detectree2VerificationService.listComparisons(projectId);

        // Phase 10: Digital Twin
        var twins = digitalTwinSnapshotRepository.findByProjectIdOrderByCreatedAtDesc(projectId).stream()
                .limit(1)
                .map(t -> {
                    Map<String, Object> m = new LinkedHashMap<>();
                    m.put("id", t.getId());
                    m.put("snapshot_label", t.getSnapshotLabel());
                    m.put("overall_compliance_status", t.getOverallComplianceStatus());
                    m.put("overall_risk_score", t.getOverallRiskScore());
                    m.put("latest_ndvi_mean", t.getLatestNdviMean());
                    m.put("created_at", t.getCreatedAt() != null ? t.getCreatedAt().toString() : "");
                    return m;
                }).toList();

        Map<String, Object> out = new LinkedHashMap<>();
        out.put("project", projectSummary);
        out.put("baselines", baselines);
        out.put("satellite_observations", observations);
        out.put("environmental_changes", changeZones);
        out.put("risk_assessments", risks);
        out.put("field_inspections", inspections);
        out.put("compliance_assessments", compliance);
        out.put("tree_crowns", treeCrowns);
        out.put("tree_anomalies", treeAnomalies);
        out.put("tree_comparisons", treeComparisons);
        out.put("digital_twin", twins);
        return out;
    }

    @Transactional(readOnly = true)
    public Map<String, Object> getStacNdviOverlay(UUID projectId, Double lat, Double lon, double radiusM, double maxCloud, String targetDate) {
        Project project = projectService.getProjectEntityAuthorized(projectId);
        double[] coords = resolveCoords(project, lat, lon);
        return rasterServiceClient.fetchStacNdvi(coords[0], coords[1], Math.min(10000.0, Math.max(200.0, radiusM)), maxCloud, targetDate);
    }

    @Transactional(readOnly = true)
    public Map<String, Object> getCanopyHeightScan(UUID projectId, Double lat, Double lon, double radiusM) {
        Project project = projectService.getProjectEntityAuthorized(projectId);
        double[] coords = resolveCoords(project, lat, lon);
        return rasterServiceClient.scanCanopyHeight(coords[0], coords[1], Math.min(5000.0, Math.max(100.0, radiusM)), 3.0);
    }

    private double[] resolveCoords(Project project, Double lat, Double lon) {
        if (lat != null && lon != null) {
            return new double[]{lat, lon};
        }
        if (project.getBoundary() != null) {
            Point c = project.getBoundary().getCentroid();
            return new double[]{c.getY(), c.getX()};
        }
        return new double[]{28.6139, 77.2090};
    }
}
