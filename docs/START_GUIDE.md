# RITAM Local Setup & Start Guide

## 1. Prerequisites
- **Git**, **Java 21**, **Maven 3.9+**, **Node.js 20+ & npm**
- **PostgreSQL 18** + **PostGIS 3.7** (`ritam_db`, `ritam_user`)
- **Python 3.12** (with isolated `.venv` per service)

## 2. Database Setup
```sql
CREATE USER ritam_user WITH PASSWORD '<your-local-password>';
CREATE DATABASE ritam_db OWNER ritam_user;
\c ritam_db
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
```

## 3. Environment Configuration
Copy `backend-java/.env.example` to `backend-java/.env` and set `DATABASE_URL`, `DATABASE_USER`, `DATABASE_PASSWORD`, and `SECRET_KEY` (256-bit JWT secret). Never commit `.env`.

## 4. Start Services
```powershell
# 1. Raster Service (port 8094)
cd ai\ritam-raster-service
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8094

# 2. Vision Service (port 8095)
cd ai\ritam-vision-service
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8095

# 3. Spring Boot Backend (port 8000, loading backend-java/.env)
cd backend-java
Get-Content .env | ForEach-Object { if ($_ -match '^([^#=]+)=(.*)$') { [Environment]::SetEnvironmentVariable($matches[1].Trim(), $matches[2].Trim(), 'Process') } }
mvn spring-boot:run

# 4. Frontend (port 5173)
cd frontend
npm install
npm run dev -- --host --port 5173
```

Open **http://localhost:5173/** and **http://localhost:8000/swagger-ui.html**.
