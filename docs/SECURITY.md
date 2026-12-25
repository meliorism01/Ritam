# RITAM Security Architecture

- **Authentication:** Stateless JWT (`JwtTokenProvider`, `JwtAuthenticationFilter`) with BCrypt password hashing (`SecurityConfig.java`).
- **Multi-Tenant Isolation:** Every project-scoped service calls `projectService.getProjectEntityAuthorized(projectId)` enforcing `organization_id` isolation (non-AUTHORITY users cannot access other organizations' records).
- **IDOR Prevention:** Child resources (e.g., `Detectree2VerificationService.listAnomalyReviews`) verify parent `projectId` ownership before querying.
- **Storage Security:** `LocalFileStorageService` enforces SHA-256 hashing, duplicate detection, and path-traversal protection without exposing absolute paths to the frontend.
- **Secrets Management:** `.env` files are gitignored; `.env.example` contains safe placeholders only.
