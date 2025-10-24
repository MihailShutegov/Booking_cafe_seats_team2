# Cafe Reservation System - Project Structure & CI/CD Analysis Report

**Project Location:** `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2`
**Current Branch:** `feature/ci_cd`
**Main Branch:** `develop`
**Date:** October 24, 2025

---

## 1. PROJECT OVERVIEW

### 1.1 Purpose
FastAPI application for managing cafe seat reservations with:
- User authentication and role-based access
- Cafe and table management
- Booking and reservation system
- Notifications and reminders via Celery
- Media file management
- Redis caching
- Comprehensive logging

### 1.2 Technology Stack
- **Backend:** Python 3.12+, FastAPI, SQLAlchemy 2.0
- **Database:** PostgreSQL 17
- **Cache:** Redis 7
- **Message Broker:** RabbitMQ 3.13
- **Task Queue:** Celery 5.5
- **Monitoring:** Flower
- **Web Server:** Nginx (Alpine)
- **ORM/Migrations:** SQLAlchemy + Alembic
- **Code Quality:** Ruff (linter & formatter)
- **Testing:** Pytest + pytest-asyncio

---

## 2. DIRECTORY STRUCTURE

### 2.1 Overall Layout
```
53_54_booking_cafe_seats_team2/
├── src/                              # Application source code
│   ├── app/                          # Main FastAPI application
│   │   ├── api/                      # API endpoints & routers
│   │   ├── core/                     # Core configuration & utilities
│   │   ├── crud/                     # Database CRUD operations
│   │   ├── logging/                  # Logging system
│   │   ├── models/                   # SQLAlchemy ORM models
│   │   ├── schemas/                  # Pydantic validation schemas
│   │   ├── services/                 # Business logic services
│   │   ├── tasks/                    # Celery tasks
│   │   ├── scripts/                  # Utility scripts
│   │   └── main.py                   # Application entry point
│   ├── alembic/                      # Database migrations
│   ├── logs/                         # Application logs
│   ├── media/                        # Uploaded media files
│   └── requirements.txt              # Python dependencies (78 packages)
│
├── tests/                            # Automated test suite
│   ├── conftest.py                   # Test fixtures & configuration
│   ├── test_validators.py            # Schema validator tests
│   ├── test_auth.py                  # Authentication tests
│   ├── test_user_crud.py             # User CRUD tests
│   ├── test_user_endpoints.py        # API endpoint tests
│   └── test_api_validators.py        # API validator tests
│
├── infra/                            # Infrastructure & Docker files
│   ├── Dockerfile.prod               # Production Docker image
│   ├── docker-compose.yml            # Development Docker Compose
│   ├── docker-compose.prod.yml       # Production Docker Compose (build)
│   ├── docker-compose.prod.hub.yml   # Production Docker Compose (Hub image)
│   ├── entrypoint.sh                 # Container entry point script
│   ├── nginx.conf                    # Nginx configuration
│   ├── .env.example                  # Environment variables template
│   ├── .env                          # Actual environment (production secrets)
│   ├── README.prod.md                # Production deployment guide
│   ├── QUICK_START.md                # Quick start for deployment
│   ├── DOCKER_HUB_GUIDE.md           # Docker Hub instructions
│   ├── MEDIA_FIX.md                  # Media handling documentation
│   ├── rabbitmq_data/                # RabbitMQ data (volume)
│   └── redis_data/                   # Redis data (volume)
│
├── docs/                             # Documentation
│   ├── DEVELOPER_CHECKLIST.md        # Development checklist
│   ├── ENV_SETUP.md                  # Environment setup guide
│   ├── GIT_WORKFLOW.md               # Git workflow documentation
│   ├── MIGRATIONS.md                 # Database migrations guide
│   ├── TESTS_README.md               # Testing guide
│   ├── CELERY_SETUP.md               # Celery configuration
│   ├── REDIS_CACHE_SETUP.md          # Redis caching setup
│   ├── DOCKER_COMPOSE_USAGE.md       # Docker Compose usage
│   ├── PRESENTATION.md               # Project presentation
│   └── review/                       # API endpoint reviews
│
├── .github/workflows/                # GitHub Actions workflows
│   ├── main.yml                      # Main CI/CD workflow (currently empty)
│   └── style_check.yml               # Code style checking
│
├── .gitignore                        # Git ignore patterns
├── .pre-commit-config.yaml           # Pre-commit hooks configuration
├── pytest.ini                        # Pytest configuration
├── ruff.toml                         # Ruff linter configuration
├── requirements_style.txt            # Style checking dependencies
└── README.md                         # Main project documentation
```

---

## 3. DOCKER & INFRASTRUCTURE

### 3.1 Docker Compose Architecture

#### Services:
1. **PostgreSQL 17** (`db`)
   - Container: `cafe_db_prod`
   - Port: 5432
   - Health check: pg_isready
   - Volume: `postgres_data`

2. **PgAdmin 4** (`pgadmin`)
   - Container: `cafe_pgadmin_prod`
   - Port: 5050
   - Web UI for database management
   - Depends on: PostgreSQL (healthy)

3. **Redis 7** (`redis`)
   - Container: `cafe_redis_prod`
   - Port: 6379
   - AOF persistence enabled
   - Health check: redis-cli ping
   - Volume: `redis_data`

4. **RabbitMQ 3.13** (`rabbitmq`)
   - Container: `cafe_rabbitmq_prod`
   - Ports: 5672 (AMQP), 15672 (Management UI)
   - Health check: rabbitmq-diagnostics ping
   - Volume: `rabbitmq_data`

5. **FastAPI Backend** (`backend`)
   - Container: `cafe_backend_prod`
   - Port: 8000 (internal, exposed via Nginx)
   - Command: `["backend"]` (from entrypoint.sh)
   - Depends on: PostgreSQL, Redis, RabbitMQ (all healthy)
   - Environment: Database, Redis, RabbitMQ URLs
   - Volumes: `media_data`, `logs_data`

6. **Celery Worker** (`celery_worker`)
   - Container: `cafe_celery_worker_prod`
   - Command: `["celery_worker"]`
   - Depends on: PostgreSQL, Redis, RabbitMQ (all healthy)
   - Volumes: `logs_data`

7. **Flower** (`flower`)
   - Container: `cafe_flower_prod`
   - Port: 5555 (Celery task monitoring)
   - Command: `["flower"]`
   - Depends on: RabbitMQ (healthy), Celery Worker (started)

8. **Nginx** (`nginx`)
   - Container: `cafe_nginx_prod`
   - Port: 80 (production HTTP)
   - Static file serving: `/media/`
   - Reverse proxy: Backend services
   - Configuration: `infra/nginx.conf`

### 3.2 Dockerfile.prod Details
```dockerfile
Base Image: python:3.12-slim
Working Directory: /app
Workdir for app: /app/src

Dependencies installed:
- gcc (C compiler)
- postgresql-client (for database tools)

Key features:
- Copies requirements and installs dependencies
- Copies source code
- Sets up media and logs directories with proper permissions
- Uses entrypoint.sh for multi-mode execution
- Environment variables: PYTHONPATH=/app/src, PYTHONUNBUFFERED=1
- Exposed ports: 8000
```

### 3.3 Entry Point Script (`infra/entrypoint.sh`)
Multi-mode startup script with service dependency checks:

**Modes:**
1. `backend` - FastAPI application
   - Waits for PostgreSQL, Redis, RabbitMQ
   - Runs Alembic migrations
   - Starts uvicorn with 1 worker initially
   - Listens on 0.0.0.0:8000

2. `celery_worker` - Celery task worker
   - Waits for PostgreSQL, Redis, RabbitMQ
   - Executes `python scripts/celery_worker.py`

3. `flower` - Celery monitoring
   - Waits for RabbitMQ only
   - Executes `python scripts/flower_monitor.py`

**Features:**
- Health checks with connection verification
- Service readiness verification
- Database migration automation
- Directory permission management

---

## 4. BACKEND STRUCTURE

### 4.1 Core Configuration

**Location:** `src/app/core/config.py`

**Settings Class (BaseSettings):**
```python
class Settings:
    # Application
    app_title = 'Cafe Reservation System'
    secret: str
    jwt_token_lifetime: int = 3600
    user_password_min_len: int = 8
    
    # PostgreSQL
    postgres_host, port, user, password, db
    
    # Redis
    redis_host, port, db, password, cache_ttl
    redis_url: @property (generates connection string)
    
    # RabbitMQ/Celery
    rabbitmq_host, port, user, password
    celery_broker_url, celery_result_backend
    
    # Logging
    log_level, log_format, log_file, rotation, retention
    
    # Environment file location: ../infra/.env
```

### 4.2 API Structure

**Main Router:** `src/app/api/routers.py`

**Endpoints:**
- `/auth` - Authentication & token management
- `/users` - User management
- `/cafes` - Cafe management
- `/tables` - Table management
- `/timeslots` - Time slot management
- `/bookings` - Reservation management
- `/dishes` - Menu management
- `/media` - File uploads
- `/actions` - Promotions & actions

### 4.3 Database Models

**Location:** `src/app/models/`

Models:
- `user.py` - User and role management
- `cafe.py` - Cafe information
- `table.py` - Cafe tables
- `time_slot.py` - Availability slots
- `booking.py` - Reservations
- `dish.py` - Menu items
- `media.py` - File metadata
- `action.py` - Promotions
- `associations.py` - Many-to-many relationships

### 4.4 Schemas (Validation)

**Location:** `src/app/schemas/`

- `user.py` - User registration, login, profile
- `cafe.py` - Cafe CRUD schemas
- `table.py` - Table schemas
- `timeslot.py` - Time slot schemas
- `booking.py` - Booking schemas
- `dish.py` - Dish schemas
- `media.py` - Media/file schemas
- `action.py` - Action schemas
- `validators.py` - Custom validators
- `error.py` - Error response schemas

### 4.5 Services & Tasks

**Notification System:**
- `src/app/services/notification_service.py`
- `src/app/tasks/notifications.py` - Celery tasks for notifications
- `src/app/tasks/reminders.py` - Reminder scheduling

**Features:**
- High-priority notification queues
- Reminder scheduling (24h, 1h, 15min before booking)
- Automatic cancellation on booking deletion

---

## 5. ENVIRONMENT VARIABLES

### 5.1 Environment File Structure

**Location:** `infra/.env.example` & `infra/.env`

```env
# Application Settings
SECRET=<secret-key>
FIRST_SUPERUSER_EMAIL=<admin-email>
FIRST_SUPERUSER_PASSWORD=<admin-password>
USER_PASSWORD_MIN_LEN=8
JWT_TOKEN_LIFETIME=3600

# PostgreSQL Database
POSTGRES_HOST=db
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=<db-password>
POSTGRES_DB=cafe_reservation_system

# PgAdmin
PGADMIN_DEFAULT_EMAIL=admin@admin.com
PGADMIN_DEFAULT_PASSWORD=<pgadmin-password>
PGADMIN_PORT=5050

# Redis
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=<optional-redis-password>
REDIS_DB=0

# RabbitMQ
RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_MANAGEMENT_PORT=15672
RABBITMQ_USER=admin
RABBITMQ_PASSWORD=<rabbitmq-password>

# Celery
CELERY_BROKER_URL=amqp://<user>:<password>@<host>:<port>//

# Flower
FLOWER_PORT=5555
FLOWER_USER=admin
FLOWER_PASSWORD=<flower-password>

# Nginx
NGINX_PORT=80

# Docker Image (for docker-compose.prod.hub.yml)
DOCKER_IMAGE=<dockerhub-username>/cafe-reservation:version
```

---

## 6. BUILD PROCESSES

### 6.1 Local Development Build

**Development Docker Compose:**
```bash
cd infra
docker-compose up -d
```

**Builds from source:** Uses `docker-compose.yml`

### 6.2 Production Build

**Option 1: Build locally then push to Docker Hub**
```bash
docker build -f infra/Dockerfile.prod -t <username>/cafe-reservation:v1.0.0 .
docker push <username>/cafe-reservation:v1.0.0
```

**Option 2: Use pre-built image from Docker Hub**
```bash
# Uses docker-compose.prod.hub.yml
# Image pulled from DOCKER_IMAGE env variable
```

### 6.3 Build Process (Dockerfile.prod)

1. Base image: `python:3.12-slim`
2. Install system dependencies (gcc, postgresql-client)
3. Install Python requirements
4. Copy source code
5. Create media/logs directories with 755 permissions
6. Copy entrypoint script and make executable
7. Set PYTHONPATH and PYTHONUNBUFFERED
8. Expose port 8000

### 6.4 Database Migrations

**Automated on startup:**
- Entrypoint runs: `alembic upgrade head`
- Only runs on `backend` mode

**Manual migration:**
```bash
docker-compose exec backend alembic upgrade head
docker-compose exec backend alembic current
docker-compose exec backend alembic downgrade -1
```

---

## 7. TESTING CONFIGURATION

### 7.1 Pytest Configuration

**Location:** `pytest.ini`

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
pythonpath = src
asyncio_mode = auto

markers:
  - unit: Unit tests (DB disabled, isolated)
  - integration: Integration tests (with DB)
  - auth: Authentication tests
  - crud: CRUD operation tests
  - validators: Validator tests
  - endpoints: API endpoint tests
  - slow: Slow tests
  - fast: Fast tests
```

### 7.2 Test Coverage Configuration

```ini
[coverage:run]
source = src/app
omit = */tests/*, */venv/*, */__pycache__/*, */migrations/*, */alembic/*

[coverage:report]
exclude_lines = pragma: no cover, def __repr__, raise NotImplementedError, ...
```

### 7.3 Existing Tests

**Location:** `tests/`

- `test_validators.py` - Schema validation tests
- `test_auth.py` - Authentication & authorization tests
- `test_user_crud.py` - User CRUD operation tests
- `test_user_endpoints.py` - API endpoint tests
- `test_api_validators.py` - API validation tests

**Running Tests:**
```bash
pytest tests/ -v
pytest tests/ --cov=src/app --cov-report=html
pytest tests/ -m unit  # Run only unit tests
```

---

## 8. CODE QUALITY & LINTING

### 8.1 Ruff Configuration

**Location:** `ruff.toml`

```toml
line-length = 79
target-version = "py311"
required-version = ">=0.11.11"

format:
  - quote-style = "single"
  - docstring-code-format = true
  - line-ending = "lf"

lint:
  ignore = ["E265", "F811", "D100", "D105", "D104", "D203", "D211", "D213", "N818", "W505", "ANN401"]
  select = ["E3", "E5", "E4", "E7", "E9", "W", "C90", "I", "N", "D", "F", "ANN", "ASYNC", "A", "COM", "RET"]
  max-complexity = 10
  max-doc-length = 79
```

### 8.2 GitHub Actions Workflows

#### Current Workflows

**1. Style Check Workflow** (`style_check.yml`)
```yaml
on: [pull_request, push to develop/master/main]
runs-on: ubuntu-latest
Python: 3.11
Tool: ruff 0.11.11
Command: python -m ruff check ./src
Continue-on-error: true
```

**2. Main Workflow** (`main.yml`)
- Currently empty (only contains `name: main`)
- Ready for expansion

---

## 9. DEPLOYMENT & DOCUMENTATION

### 9.1 Deployment Guides

**`infra/README.prod.md`** - Comprehensive production guide covering:
- Architecture overview
- Prerequisites
- Environment setup
- Running with docker-compose
- Service access URLs
- Database migrations
- Monitoring and maintenance
- Backup and recovery procedures
- Security recommendations

**`infra/QUICK_START.md`** - Quick start for deployment:
- Docker Hub image building
- Minimal files needed for production
- Environment configuration
- Service startup
- Service access points
- Image updates
- Troubleshooting

**`infra/DOCKER_HUB_GUIDE.md`** - Docker Hub integration guide

**`docs/DOCKER_COMPOSE_USAGE.md`** - Docker Compose usage documentation

---

## 10. DEPENDENCIES

### 10.1 Core Dependencies

**From `src/requirements.txt` (78 packages):**

```
Web Framework:
- fastapi==0.116.2
- uvicorn==0.37.0
- starlette==0.48.0

Database:
- SQLAlchemy==2.0.43
- asyncpg==0.30.0
- alembic==1.16.5
- psycopg2-binary

Authentication:
- fastapi-users==14.0.1
- fastapi-users-db-sqlalchemy==7.0.0
- python-jose
- bcrypt==4.3.0

Background Tasks:
- celery==5.5.3
- flower==2.0.1
- kombu==5.5.4
- amqp==5.3.1

Cache/Session:
- redis==6.4.0

Data Validation:
- pydantic==2.11.9
- pydantic-settings==2.11.0
- email_validator==2.2.0

Image Processing:
- pillow==11.3.0

Logging:
- loguru==0.7.2

Testing:
- pytest==8.4.2
- pytest-asyncio==1.2.0
- httpx==0.28.1

Code Quality:
- ruff==0.11.11
- pre-commit==4.2.0

Plus 40+ additional supporting libraries
```

---

## 11. KEY FEATURES FOR CI/CD PIPELINE

### 11.1 Existing Infrastructure Ready for CI/CD

1. **Docker containerization** - Production-ready Dockerfile
2. **Multi-service composition** - docker-compose files for all environments
3. **Environment management** - Centralized .env configuration
4. **Database migrations** - Automated via Alembic in entrypoint
5. **Health checks** - All services have health checks configured
6. **Logging** - Loguru-based comprehensive logging
7. **Testing suite** - Pytest with coverage reporting
8. **Code quality** - Ruff linting already configured
9. **Entry point script** - Multi-mode startup for different services
10. **GitHub Actions setup** - Existing workflow files (partially implemented)

### 11.2 CI/CD Pipeline Opportunities

**Build Stage:**
- Ruff code style checks
- Unit tests execution
- Integration tests (with test database)
- Docker image build
- Docker image push to registry

**Deploy Stage:**
- Database migration verification
- Service health checks
- Smoke testing
- Rolling deployment or blue-green strategy

**Monitoring:**
- Log aggregation
- Error tracking
- Performance metrics
- Service availability checks

---

## 12. NETWORK TOPOLOGY

### 12.1 Docker Network

**Network Name:** `cafe_network` (bridge driver)

**Service Communication:**
```
Client (http://localhost)
  ↓
Nginx (cafe_nginx_prod)
  ↓
FastAPI Backend (cafe_backend_prod:8000)
  ↓
PostgreSQL (cafe_db_prod:5432)
Redis (cafe_redis_prod:6379)
RabbitMQ (cafe_rabbitmq_prod:5672)
  ↓
Celery Worker (cafe_celery_worker_prod)
Flower UI (cafe_flower_prod:5555)
```

### 12.2 External Access Points

```
Port 80:   Nginx (main entry point)
Port 5050: PgAdmin (database management)
Port 5555: Flower (Celery monitoring)
Port 15672: RabbitMQ Management
```

---

## 13. SECURITY CONSIDERATIONS

### 13.1 Current Security Features

1. **Password encryption:** Bcrypt for user passwords
2. **JWT authentication:** Token-based API access (3600s lifetime)
3. **Health checks:** Service availability verification
4. **Logging:** Detailed operation logging
5. **Nginx security headers:**
   - X-Frame-Options: SAMEORIGIN
   - X-Content-Type-Options: nosniff
   - X-XSS-Protection: 1; mode=block

### 13.2 Production Recommendations

1. Change all default passwords
2. Use strong secrets (16+ characters)
3. Enable HTTPS/SSL
4. Implement firewall rules
5. Use secrets management
6. Regular image updates
7. Implement monitoring and alerts
8. Configure access controls for admin UIs
9. Set up database backups
10. Implement rate limiting

---

## 14. MAINTENANCE & OPERATIONS

### 14.1 Useful Commands

**Service Management:**
```bash
# View status
docker-compose ps

# View logs
docker-compose logs -f backend
docker-compose logs -f celery_worker

# Restart service
docker-compose restart backend

# Rebuild image
docker-compose up -d --build backend
```

**Database:**
```bash
# Backup
docker-compose exec db pg_dump -U postgres cafe_reservation_system > backup.sql

# Restore
docker-compose exec -T db psql -U postgres cafe_reservation_system < backup.sql
```

**Monitoring:**
```bash
# Check resource usage
docker stats

# Check health
curl http://localhost/health

# Database status
docker-compose exec db pg_isready -U postgres
```

---

## 15. DOCUMENTATION REFERENCES

**Key Documentation Files:**
- `README.md` - Main project documentation (comprehensive)
- `infra/README.prod.md` - Production deployment details
- `infra/QUICK_START.md` - Quick deployment guide
- `docs/DEVELOPER_CHECKLIST.md` - Developer workflow
- `docs/CELERY_SETUP.md` - Task queue setup
- `docs/REDIS_CACHE_SETUP.md` - Caching configuration
- `docs/MIGRATIONS.md` - Database migration procedures
- `docs/TESTS_README.md` - Testing guide
- `.github/workflows/style_check.yml` - Existing linting workflow

---

## SUMMARY FOR CI/CD PIPELINE DEVELOPMENT

**Ready Components:**
- Containerization (Dockerfile, Docker Compose)
- Code quality tools (Ruff, pre-commit)
- Testing framework (Pytest, coverage)
- GitHub Actions infrastructure
- Environment management (.env files)
- Database migrations (Alembic)
- Health checks (service availability)

**Recommended Pipeline Stages:**

1. **Trigger:** Push to develop/feature branches, PR creation
2. **Lint:** Ruff code quality checks
3. **Test:** Unit tests, integration tests
4. **Build:** Docker image creation
5. **Push:** Push to Docker Hub/Registry
6. **Deploy:** docker-compose pull & up
7. **Verify:** Health checks, smoke tests
8. **Monitor:** Service availability, log checking

