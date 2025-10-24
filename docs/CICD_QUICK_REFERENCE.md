# Cafe Reservation System - Quick Reference for CI/CD

## Key Files Locations

### Infrastructure & Deployment
- **Docker Production:** `/infra/Dockerfile.prod` - Multi-stage Python 3.12 build
- **Compose Files:** 
  - `docker-compose.yml` (dev, builds from source)
  - `docker-compose.prod.yml` (production, builds from source)
  - `docker-compose.prod.hub.yml` (production, uses Docker Hub image)
- **Entry Point:** `/infra/entrypoint.sh` - Multi-mode startup (backend/celery_worker/flower)
- **Web Server:** `/infra/nginx.conf` - Reverse proxy + static file serving
- **Environment:** `/infra/.env.example` & `/infra/.env` - Configuration templates

### Source Code
- **Main App:** `/src/app/main.py` - FastAPI entry point
- **Config:** `/src/app/core/config.py` - Pydantic Settings (reads from /infra/.env)
- **API Routes:** `/src/app/api/routers.py` - Router configuration
- **Models:** `/src/app/models/` - SQLAlchemy ORM models (8 models)
- **Schemas:** `/src/app/schemas/` - Pydantic validation schemas
- **Tasks:** `/src/app/tasks/` - Celery tasks (notifications, reminders)
- **Database Migrations:** `/src/alembic/` - Alembic version control

### Testing & Quality
- **Tests:** `/tests/` - 5 test modules (validators, auth, crud, endpoints)
- **Pytest Config:** `pytest.ini` - Test discovery, markers, coverage settings
- **Ruff Config:** `ruff.toml` - Linting rules, line length 79
- **Pre-commit:** `.pre-commit-config.yaml` - Git hooks configuration

### GitHub Actions
- **Style Check:** `.github/workflows/style_check.yml` - Ruff linting on PRs/push
- **Main Workflow:** `.github/workflows/main.yml` - Currently empty (placeholder)

### Dependencies
- **App Requirements:** `/src/requirements.txt` - 78 packages
- **Style Requirements:** `requirements_style.txt` - Ruff dependencies

---

## Service Architecture (Production)

### 8 Containerized Services

```
EXTERNAL ACCESS POINTS:
├── Port 80    → Nginx (reverse proxy + static files)
├── Port 5050  → PgAdmin (database management)
├── Port 5555  → Flower (Celery monitoring)
└── Port 15672 → RabbitMQ Management

INTERNAL NETWORK (cafe_network bridge):
├── PostgreSQL 17      (5432)  - Main database, health check enabled
├── Redis 7            (6379)  - Cache + AOF persistence
├── RabbitMQ 3.13      (5672)  - Message broker, management UI (15672)
├── FastAPI Backend    (8000)  - API server, db migrations on startup
├── Celery Worker      (none)  - Background task processor
├── Flower             (5555)  - Task monitoring UI
└── Nginx              (80)    - Load balancer + media serving
```

### Health Checks
- PostgreSQL: `pg_isready` every 10s
- Redis: `redis-cli ping` with optional auth every 10s
- RabbitMQ: `rabbitmq-diagnostics ping` every 10s

### Volumes (Persistent Data)
- `postgres_data` - Database files
- `redis_data` - Cache persistence
- `rabbitmq_data` - Message queue data
- `media_data` - Uploaded files
- `logs_data` - Application logs
- `pgadmin_data` - Database UI configuration

---

## Environment Configuration

### Critical Variables
```env
# Secrets (change for production)
SECRET=<secret-key>
POSTGRES_PASSWORD=<db-password>
REDIS_PASSWORD=<optional>
RABBITMQ_PASSWORD=<rabbitmq-password>
FLOWER_PASSWORD=<flower-password>

# Admin Account
FIRST_SUPERUSER_EMAIL=<admin-email>
FIRST_SUPERUSER_PASSWORD=<admin-password>

# Docker Hub Image (for prod.hub.yml only)
DOCKER_IMAGE=<username>/cafe-reservation:version
```

### Host Configuration
Database, Redis, RabbitMQ use internal hostnames when running in Docker:
- `POSTGRES_HOST=db` (not localhost)
- `REDIS_HOST=redis` (not localhost)
- `RABBITMQ_HOST=rabbitmq` (not localhost)

---

## Build & Deployment Processes

### Local Development
```bash
cd infra
docker-compose up -d  # Builds from source
```

### Production (Docker Hub image)
```bash
# Step 1: Build & Push (done once, CI/CD could automate)
docker build -f infra/Dockerfile.prod -t alexeyfilichkin/cafe-reservation:v1.0.0 .
docker push alexeyfilichkin/cafe-reservation:v1.0.0

# Step 2: Deploy (done on server)
cd /app/infra
docker-compose -f docker-compose.prod.hub.yml up -d
```

### Database Migrations
- **Automatic:** Entrypoint runs `alembic upgrade head` on backend start
- **Manual:** `docker-compose exec backend alembic upgrade head`

---

## Testing Infrastructure

### Test Types (Pytest Markers)
- `@pytest.mark.unit` - Fast, no DB
- `@pytest.mark.integration` - With DB
- `@pytest.mark.auth` - Authentication tests
- `@pytest.mark.crud` - CRUD operations
- `@pytest.mark.validators` - Schema validation
- `@pytest.mark.endpoints` - API endpoints

### Running Tests
```bash
pytest tests/ -v                              # All tests, verbose
pytest tests/ --cov=src/app --cov-report=html # With coverage
pytest tests/ -m unit                         # Only unit tests
pytest tests/ -m integration                  # Only integration tests
```

### Test Files
- `test_validators.py` - Pydantic schema validation
- `test_auth.py` - JWT authentication, user roles
- `test_user_crud.py` - CRUD operations
- `test_user_endpoints.py` - API endpoint testing
- `test_api_validators.py` - Input validation

---

## Code Quality & Linting

### Ruff Configuration
- **Line length:** 79 characters
- **Target:** Python 3.11+
- **Quote style:** Single quotes
- **Format:** Unix line endings (LF)

### Pre-commit Hooks
```bash
pre-commit install          # Install hooks
pre-commit run --all-files  # Run manually
```

### GitHub Actions: Style Check
- Triggered on: PRs + pushes to develop/master/main
- Tool: Ruff 0.11.11
- Python: 3.11
- Continue on error: Yes (informational only)

---

## Key Entrypoint Modes

### Mode: backend
1. Wait for PostgreSQL health check
2. Wait for Redis health check
3. Wait for RabbitMQ health check
4. Run `alembic upgrade head`
5. Start FastAPI: `uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1`

### Mode: celery_worker
1. Wait for PostgreSQL health check
2. Wait for Redis health check
3. Wait for RabbitMQ health check
4. Execute `python scripts/celery_worker.py`

### Mode: flower
1. Wait for RabbitMQ health check
2. Execute `python scripts/flower_monitor.py`

---

## API Endpoint Groups

- `/auth` - Authentication (login, register, tokens)
- `/users` - User management (CRUD, profile)
- `/cafes` - Cafe information
- `/tables` - Table management
- `/timeslots` - Availability scheduling
- `/bookings` - Reservations (create, view, cancel)
- `/dishes` - Menu items
- `/media` - File uploads (images)
- `/actions` - Promotions & special offers

---

## Celery Tasks

### Notification Tasks
- **Queue:** notifications
- **Priority:** 9 (high)
- **Purpose:** Notify managers of booking changes

### Reminder Tasks
- **Queue:** reminders
- **Priority:** 5 (medium)
- **Purpose:** Remind users before bookings (24h, 1h, 15min)

### Task Broker
- Message broker: RabbitMQ (amqp://...)
- Result backend: Redis
- Worker: Celery 5.5

---

## Critical Configurations

### Database Connection
```python
postgresql+asyncpg://{user}:{password}@{host}:{port}/{db}
# From config.py - uses environment variables
```

### Redis Connection
```python
redis://:{password}@{host}:{port}/{db}
# Optional password, defaults to no auth
```

### RabbitMQ Connection
```
amqp://{user}:{password}@{host}:{port}//
```

---

## Recommended CI/CD Pipeline Structure

### Stage 1: Lint (5 min)
- Ruff code style checks
- Python version: 3.12 (same as production)

### Stage 2: Test (15 min)
- Unit tests (pytest -m unit)
- Integration tests (pytest -m integration)
- Coverage report generation

### Stage 3: Build (10 min)
- Docker image build: `docker build -f infra/Dockerfile.prod ...`
- Build verification

### Stage 4: Push (5 min)
- Push to Docker Hub/Registry
- Tag with version/commit hash

### Stage 5: Deploy (10 min)
- Pull new image
- Run: `docker-compose -f docker-compose.prod.hub.yml up -d`
- Verify health checks

### Stage 6: Smoke Tests (5 min)
- Health endpoint check
- Database connectivity
- API basic functionality

---

## Important Notes for CI/CD

1. **Migrations are automatic:** Backend entrypoint runs alembic automatically
2. **Service dependencies:** Backend waits for DB/Redis/RabbitMQ to be healthy
3. **Multi-mode entry:** Same Docker image, different startup modes
4. **Environment isolation:** All config via .env file
5. **Health checks built-in:** All services have health checks
6. **Stateless backend:** Can scale horizontally (modify entrypoint workers)
7. **Celery queues:** Priority-based task execution
8. **Log persistence:** Logs available in volumes for monitoring
9. **Pre-commit hooks:** Local validation before push
10. **Test database:** Separate test configuration needed for CI

---

## Files to Monitor for Changes

### For CI/CD updates:
- `.github/workflows/*.yml` - Workflow definitions
- `infra/Dockerfile.prod` - Build changes
- `infra/entrypoint.sh` - Startup changes
- `src/requirements.txt` - Dependency changes
- `pytest.ini` - Test configuration
- `ruff.toml` - Code quality rules

### For deployment:
- `infra/docker-compose.prod.hub.yml` - Deployment config
- `infra/nginx.conf` - Web server routing
- `src/alembic/versions/` - Database schema changes
- `infra/.env.example` - Environment variables

