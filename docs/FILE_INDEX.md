# Cafe Reservation System - Complete File Index with Absolute Paths

**Project Root:** `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2`

## Directory Structure with Absolute Paths

### Source Code Structure

#### Main Application Source
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/main.py` - FastAPI entry point
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/__init__.py` - Package initializer
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/requirements.txt` - 78 Python dependencies

#### Core Configuration
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/config.py` - Settings (Pydantic BaseSettings)
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/db.py` - Database setup
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/redis.py` - Redis client
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/celery_app.py` - Celery configuration
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/user.py` - User manager setup
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/base.py` - Base classes
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/constants.py` - Application constants
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/init_db.py` - Database initialization
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/image_processor.py` - Image handling
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/simple_cache.py` - Caching utilities
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/__init__.py` - Core package init

#### API Routes & Endpoints
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/routers.py` - Main router configuration
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/utils.py` - API utilities
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/validators.py` - API validators
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/__init__.py` - API package init

#### API Endpoints by Resource
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/endpoints/user.py` - User endpoints
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/endpoints/auth.py` - Authentication endpoints
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/endpoints/cafes.py` - Cafe endpoints
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/endpoints/table.py` - Table endpoints
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/endpoints/timeslot.py` - Time slot endpoints
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/endpoints/booking.py` - Booking endpoints
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/endpoints/dish.py` - Dish endpoints
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/endpoints/media.py` - Media endpoints
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/endpoints/actions.py` - Action endpoints
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/api/endpoints/__init__.py` - Endpoints package init

#### Database Models
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/models/user.py` - User model
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/models/cafe.py` - Cafe model
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/models/table.py` - Table model
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/models/time_slot.py` - TimeSlot model
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/models/booking.py` - Booking model
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/models/dish.py` - Dish model
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/models/media.py` - Media model
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/models/action.py` - Action model
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/models/associations.py` - Many-to-many associations
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/models/__init__.py` - Models package init

#### Validation Schemas (Pydantic)
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/schemas/user.py` - User schemas
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/schemas/cafe.py` - Cafe schemas
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/schemas/table.py` - Table schemas
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/schemas/timeslot.py` - TimeSlot schemas
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/schemas/booking.py` - Booking schemas
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/schemas/dish.py` - Dish schemas
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/schemas/media.py` - Media schemas
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/schemas/action.py` - Action schemas
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/schemas/base.py` - Base schemas
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/schemas/error.py` - Error schemas
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/schemas/validators.py` - Custom validators
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/schemas/__init__.py` - Schemas package init

#### CRUD Operations
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/crud/user.py` - User CRUD
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/crud/cafes.py` - Cafe CRUD
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/crud/table.py` - Table CRUD
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/crud/timeslot.py` - TimeSlot CRUD
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/crud/booking.py` - Booking CRUD
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/crud/dish.py` - Dish CRUD
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/crud/media.py` - Media CRUD
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/crud/action.py` - Action CRUD
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/crud/base.py` - Base CRUD class
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/crud/__init__.py` - CRUD package init

#### Services
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/services/notification_service.py` - Notification service
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/services/__init__.py` - Services package init

#### Celery Tasks
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/tasks/notifications.py` - Notification tasks
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/tasks/reminders.py` - Reminder tasks
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/tasks/__init__.py` - Tasks package init

#### Logging System
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/logging/logger.py` - Logger configuration
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/logging/decorators.py` - Logging decorators
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/logging/error_handler.py` - Error handling
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/logging/middleware.py` - HTTP middleware
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/logging/__init__.py` - Logging package init

#### Scripts
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/scripts/celery_worker.py` - Celery worker script
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/scripts/flower_monitor.py` - Flower monitoring script

#### Database Migrations
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/alembic/` - Alembic directory
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/alembic/versions/` - Migration versions
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/alembic/env.py` - Alembic environment
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/alembic.ini` - Alembic configuration

#### Application Logs & Media
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/logs/` - Application logs directory
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/media/` - Media files directory
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/media/images/` - Images subdirectory

### Test Suite

- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/tests/conftest.py` - Test fixtures & configuration
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/tests/test_validators.py` - Schema validator tests
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/tests/test_auth.py` - Authentication tests
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/tests/test_user_crud.py` - User CRUD tests
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/tests/test_user_endpoints.py` - User endpoint tests
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/tests/test_api_validators.py` - API validator tests
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/tests/__pycache__/` - Test cache

### Infrastructure & Docker

#### Docker Configuration
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/Dockerfile.prod` - Production Dockerfile (Python 3.12-slim base)
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/docker-compose.yml` - Development docker-compose
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/docker-compose.prod.yml` - Production docker-compose (builds from source)
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/docker-compose.prod.hub.yml` - Production docker-compose (Docker Hub image)

#### Container Startup
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/entrypoint.sh` - Multi-mode entry point script

#### Web Server
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/nginx.conf` - Nginx configuration

#### Environment & Configuration
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/.env.example` - Environment template
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/.env` - Actual environment (production secrets)

#### Infrastructure Documentation
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/README.prod.md` - Production deployment guide
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/QUICK_START.md` - Quick start guide
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/DOCKER_HUB_GUIDE.md` - Docker Hub instructions
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/MEDIA_FIX.md` - Media handling documentation

#### Data Volumes
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/rabbitmq_data/` - RabbitMQ persistent data
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/redis_data/` - Redis persistent data

### Documentation

#### Main Documentation
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/README.md` - Main project documentation (comprehensive)
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/PROJECT_EXPLORATION_REPORT.md` - Detailed project analysis
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/CICD_QUICK_REFERENCE.md` - CI/CD quick reference

#### Development Guides
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/DEVELOPER_CHECKLIST.md` - Developer workflow checklist
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/ENV_SETUP.md` - Environment setup guide
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/GIT_WORKFLOW.md` - Git workflow documentation

#### Technical Documentation
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/MIGRATIONS.md` - Database migrations guide
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/TESTS_README.md` - Testing guide
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/CELERY_SETUP.md` - Celery configuration guide
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/CELERY_IMPLEMENTATION_SUMMARY.md` - Celery implementation summary
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/REDIS_CACHE_SETUP.md` - Redis caching setup
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/DOCKER_COMPOSE_USAGE.md` - Docker Compose usage

#### API Documentation
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/openapi.json` - OpenAPI spec (JSON)
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/openapi.yml` - OpenAPI spec (YAML)
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/PRESENTATION.md` - Project presentation
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/presentation.html` - HTML presentation

#### API Endpoint Reviews
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/review/` - Review directory
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/review/actions.md` - Actions endpoint review
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/review/booking.md` - Booking endpoint review
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/review/cafes.md` - Cafes endpoint review
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/review/dish.md` - Dish endpoint review
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/review/media.md` - Media endpoint review
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/review/table.md` - Table endpoint review
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/review/timeslot.md` - TimeSlot endpoint review
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/docs/review/user.md` - User endpoint review

### GitHub Actions Workflows

- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/.github/workflows/main.yml` - Main CI/CD workflow (currently minimal)
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/.github/workflows/style_check.yml` - Code style checking workflow (Ruff)

### Configuration Files

- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/.gitignore` - Git ignore patterns
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/.pre-commit-config.yaml` - Pre-commit hooks configuration
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/.dockerignore` - Docker ignore patterns
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/pytest.ini` - Pytest configuration
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/ruff.toml` - Ruff linter configuration

### Dependencies

- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/requirements.txt` - Main application requirements (78 packages)
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/requirements_style.txt` - Style checking requirements (Ruff)

### Root Documentation

- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/README.md` - Main README with full documentation

### Repository

- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/.git/` - Git repository directory
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/.github/` - GitHub metadata and workflows

---

## Key Statistics

- **Total Python source files:** ~50+
- **Test files:** 6
- **Docker compose files:** 3
- **Documentation files:** 15+
- **Configuration files:** 6
- **Total dependencies:** 78 packages
- **Services (containerized):** 8
- **API endpoint groups:** 9
- **Database models:** 8
- **Celery task queues:** 2 (notifications, reminders)

---

## File Categories by Purpose

### CI/CD Related Files
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/.github/workflows/style_check.yml`
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/.github/workflows/main.yml`
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/pytest.ini`
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/ruff.toml`
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/Dockerfile.prod`
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/docker-compose.prod.hub.yml`

### Build & Deploy Related Files
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/entrypoint.sh`
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/requirements.txt`
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/.env.example`
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/infra/nginx.conf`

### Application Configuration Files
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/config.py`
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/app/core/celery_app.py`
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/src/alembic.ini`

### Testing Files
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/tests/`
- `/Users/alexeyfilichkin/Dev_new/53_54_booking_cafe_seats_team2/pytest.ini`

