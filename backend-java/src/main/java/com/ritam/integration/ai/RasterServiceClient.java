package com.ritam.integration.ai;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.ritam.config.RitamProperties;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.*;
import org.springframework.stereotype.Component;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.util.UriComponentsBuilder;

import java.util.Map;

@Slf4j
@Component
@RequiredArgsConstructor
public class RasterServiceClient {

    private final RestTemplate restTemplate;
    private final RitamProperties properties;
    private final ObjectMapper objectMapper;

    @SuppressWarnings("unchecked")
    public Map<String, Object> processChangeDetection(
            byte[] baselineGeoTiff,
            byte[] currentGeoTiff,
            double declineThreshold,
            double gainThreshold,
            Map<String, Object> boundaryGeoJson
    ) {
        String url = properties.getAi().getRasterServiceUrl() + "/process/change-detection";
        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        body.add("baseline_file", new NamedByteArrayResource(baselineGeoTiff, "baseline.tif"));
        body.add("current_file", new NamedByteArrayResource(currentGeoTiff, "current.tif"));
        body.add("decline_threshold", String.valueOf(declineThreshold));
        body.add("gain_threshold", String.valueOf(gainThreshold));
        if (boundaryGeoJson != null) {
            try {
                body.add("boundary_geojson", objectMapper.writeValueAsString(boundaryGeoJson));
            } catch (Exception e) {
                throw new IllegalStateException("Failed to serialize boundary GeoJSON", e);
            }
        }

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.MULTIPART_FORM_DATA);
        HttpEntity<MultiValueMap<String, Object>> request = new HttpEntity<>(body, headers);

        ResponseEntity<Map> response = restTemplate.exchange(url, HttpMethod.POST, request, Map.class);
        if (!response.getStatusCode().is2xxSuccessful() || response.getBody() == null) {
            throw new IllegalStateException("Raster service returned status " + response.getStatusCode());
        }
        return (Map<String, Object>) response.getBody();
    }

    @SuppressWarnings("unchecked")
    public Map<String, Object> fetchStacNdvi(double lat, double lon, double radiusM, double maxCloudCover, String targetDate) {
        UriComponentsBuilder uri = UriComponentsBuilder
                .fromHttpUrl(properties.getAi().getRasterServiceUrl() + "/stac/ndvi")
                .queryParam("lat", lat)
                .queryParam("lon", lon)
                .queryParam("radius_m", radiusM)
                .queryParam("max_cloud_cover", maxCloudCover);
        if (targetDate != null && !targetDate.isBlank()) {
            uri.queryParam("target_date", targetDate);
        }
        ResponseEntity<Map> response = restTemplate.getForEntity(uri.toUriString(), Map.class);
        return response.getBody() != null ? (Map<String, Object>) response.getBody() : Map.of();
    }

    @SuppressWarnings("unchecked")
    public Map<String, Object> scanCanopyHeight(double lat, double lon, double radiusM, double minH) {
        String url = UriComponentsBuilder
                .fromHttpUrl(properties.getAi().getRasterServiceUrl() + "/canopy/scan")
                .queryParam("lat", lat)
                .queryParam("lon", lon)
                .queryParam("radius_m", radiusM)
                .queryParam("min_h", minH)
                .toUriString();
        ResponseEntity<Map> response = restTemplate.getForEntity(url, Map.class);
        return response.getBody() != null ? (Map<String, Object>) response.getBody() : Map.of();
    }

    private static class NamedByteArrayResource extends ByteArrayResource {
        private final String filename;

        NamedByteArrayResource(byte[] byteArray, String filename) {
            super(byteArray);
            this.filename = filename;
        }

        @Override
        public String getFilename() {
            return filename;
        }
    }
}
