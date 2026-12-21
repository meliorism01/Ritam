# RITAM Spring Boot Backend (`backend-java`)

Java / Spring Boot 3.3.5 backend for the RITAM Environmental Intelligence & Spatial Monitoring Platform.

## Stack
- Java 17+ (source-compatible with Java 21), Spring Boot 3.3.5, Maven
- Spring Security (HS256 JWT + BCrypt + RBAC + Organization multi-tenancy)
- Spring Data JPA + Hibernate Spatial (PostGIS `SRID=4326`) + Flyway
- MinIO S3 Object Storage + SHA-256 integrity hashing
- Copernicus Data Space Ecosystem (Sentinel-2 L2A) HTTP Adapter
- Apache PDFBox (PDF report export) + Springdoc OpenAPI (`/swagger-ui.html`)

## Run Locally
```bash
cd backend-java
mvn spring-boot:run
```

## Run Tests
```bash
cd backend-java
mvn -B test
```
