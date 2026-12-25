package com.ritam.geospatial;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.ritam.integration.ai.RasterServiceClient;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.MediaType;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import java.util.List;
import java.util.Map;
import java.util.UUID;

import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
class ProjectMapContextIntegrationTest {

    @Autowired private MockMvc mockMvc;
    @Autowired private ObjectMapper objectMapper;

    @MockBean private RasterServiceClient rasterServiceClient;

    private String registerToken(String email, String role, String org) throws Exception {
        MvcResult res = mockMvc.perform(post("/api/v1/auth/register")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"email":"%s","password":"Password123!","full_name":"User","role":"%s","organization_name":"%s"}
                                """.formatted(email, role, org)))
                .andExpect(status().isOk())
                .andReturn();
        return objectMapper.readTree(res.getResponse().getContentAsString()).get("access_token").asText();
    }

    @Test
    void unifiedMapContextStacNdviCanopyAndTenantIsolation() throws Exception {
        String sfx = UUID.randomUUID().toString().substring(0, 8);
        String devToken = registerToken("mapdev-" + sfx + "@ritam.org", "DEVELOPER", "MapOrgA-" + sfx);
        String rivalToken = registerToken("maprival-" + sfx + "@other.org", "DEVELOPER", "MapOrgB-" + sfx);

        MvcResult projRes = mockMvc.perform(post("/api/v1/projects/")
                        .header("Authorization", "Bearer " + devToken)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"name":"Map Context Corridor %s","description":"Unified 2D/3D map",
                                "geojson_boundary":{"type":"Polygon","coordinates":[[[77.50,28.70],[77.52,28.70],[77.52,28.72],[77.50,28.72],[77.50,28.70]]]}}
                                """.formatted(sfx)))
                .andExpect(status().isCreated())
                .andReturn();
        String projectId = objectMapper.readTree(projRes.getResponse().getContentAsString()).get("id").asText();

        // Authorized map context retrieval
        mockMvc.perform(get("/api/v1/projects/" + projectId + "/map-context")
                        .header("Authorization", "Bearer " + devToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.project.id").value(projectId))
                .andExpect(jsonPath("$.project.boundary_geojson.type").value("MultiPolygon"))
                .andExpect(jsonPath("$.tree_crowns").isArray())
                .andExpect(jsonPath("$.environmental_changes").isArray());

        // Cross-tenant isolation: rival org blocked
        mockMvc.perform(get("/api/v1/projects/" + projectId + "/map-context")
                        .header("Authorization", "Bearer " + rivalToken))
                .andExpect(status().isForbidden());

        // STAC NDVI & Canopy proxy endpoints
        when(rasterServiceClient.fetchStacNdvi(anyDouble(), anyDouble(), anyDouble(), anyDouble(), any()))
                .thenReturn(Map.of("mean_ndvi", 0.42, "source", "ELEMENT84_SENTINEL2_L2A", "corners", List.of()));
        mockMvc.perform(get("/api/v1/projects/" + projectId + "/map-context/stac-ndvi")
                        .header("Authorization", "Bearer " + devToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.mean_ndvi").value(0.42));

        when(rasterServiceClient.scanCanopyHeight(anyDouble(), anyDouble(), anyDouble(), anyDouble()))
                .thenReturn(Map.of("total", 12, "provenance", "AI_CANOPY_HEIGHT_ESTIMATE_1M"));
        mockMvc.perform(get("/api/v1/projects/" + projectId + "/map-context/canopy-height")
                        .header("Authorization", "Bearer " + devToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.total").value(12));
    }
}
