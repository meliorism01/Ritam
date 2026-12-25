package com.ritam.geospatial.controller;

import com.ritam.geospatial.service.ProjectMapContextService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.Map;
import java.util.UUID;

@RestController
@RequestMapping("/api/v1/projects/{projectId}/map-context")
@RequiredArgsConstructor
public class ProjectMapContextController {

    private final ProjectMapContextService mapContextService;

    @GetMapping
    public Map<String, Object> getUnifiedMapContext(@PathVariable UUID projectId) {
        return mapContextService.getUnifiedMapContext(projectId);
    }

    @GetMapping("/stac-ndvi")
    public Map<String, Object> getStacNdvi(
            @PathVariable UUID projectId,
            @RequestParam(required = false) Double lat,
            @RequestParam(required = false) Double lon,
            @RequestParam(defaultValue = "2000") double radius_m,
            @RequestParam(defaultValue = "20") double max_cloud_cover,
            @RequestParam(required = false) String target_date) {
        return mapContextService.getStacNdviOverlay(projectId, lat, lon, radius_m, max_cloud_cover, target_date);
    }

    @GetMapping("/canopy-height")
    public Map<String, Object> getCanopyHeight(
            @PathVariable UUID projectId,
            @RequestParam(required = false) Double lat,
            @RequestParam(required = false) Double lon,
            @RequestParam(defaultValue = "500") double radius_m) {
        return mapContextService.getCanopyHeightScan(projectId, lat, lon, radius_m);
    }
}
