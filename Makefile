.DEFAULT_GOAL := build

# Generic docker compose runner
run-docker-compose-command:
	docker compose ${command}
dc: run-docker-compose-command

# Build Docker image
build-image: command=build api
build-image: dc

# Run services
run: command=up api db
run: dc

# Stop services
stop: command=down
stop: dc

# Run command inside api container
run-command:
	docker-compose run --rm api uv run $(command)

# Database migrations
migrate: command=alembic upgrade head
migrate: run-command

migrate-revision: command=alembic revision --autogenerate -m "$(message)"
migrate-revision: run-command

# Linting & formatting
lint:
	ruff check .

lint-fix:
	ruff check --fix .

format: command=ruff format .
format: run-command

# Database management
DB_NAME=todo_db_test
DB_USER=todo_user
DB_PASSWORD=secure_password
ADMIN_DB=postgres

exec-db = docker compose exec -T db psql -U $(DB_USER) -d $(ADMIN_DB) -c

create-test-db:
	@echo "Starting database service..."
	docker compose up -d db
	@echo "Waiting for database to be ready..."
	@until docker compose exec -T db pg_isready -U $(DB_USER) -d $(ADMIN_DB); do \
		echo "Waiting for database..."; \
		sleep 2; \
	done
	$(exec-db) "DROP DATABASE IF EXISTS $(DB_NAME);"
	$(exec-db) "CREATE DATABASE $(DB_NAME);"
	@echo "Test database $(DB_NAME) created successfully"

drop-test-db:
	@echo "Dropping test database..."
	$(exec-db) "DROP DATABASE IF EXISTS $(DB_NAME);"
	@echo "Test database $(DB_NAME) dropped successfully"

migrate-test-db:
	docker compose run --rm -e POSTGRES_DB=$(DB_NAME) api uv run alembic upgrade head
# Tests
run-tests:
	docker compose run --rm -e POSTGRES_DB=$(DB_NAME) -e PYTHONPATH=/app api uv run pytest tests/ -v

run-tests-coverage:
	docker compose run --rm -e POSTGRES_DB=$(DB_NAME) -e PYTHONPATH=/app api uv run pytest tests/ --cov=app --cov-report=html --cov-report=term

quick-test: ensure-services
	docker compose --env-file .env.test run --rm -e PYTHONPATH=/app api pytest tests/ -v

ensure-services:
	@echo "Ensuring all services are running..."
	docker compose up api db -d
	@echo "Waiting for services to be ready..."
	@until docker compose exec -T db pg_isready -U $(DB_USER) -d $(ADMIN_DB); do \
		echo "Waiting for database..."; \
		sleep 2; \
	done
	@echo "All services are ready"

tests: ensure-services create-test-db migrate-test-db run-tests drop-test-db

tests-coverage: ensure-services create-test-db migrate-test-db run-tests-coverage drop-test-db

# Development helpers
shell: command=bash
shell: run-command

python-shell: command=python
python-shell: run-command

# Database shells
db-shell: command=exec db psql -U $(DB_USER) -d $(POSTGRES_DB)
db-shell: dc

db-shell-admin: command=exec db psql -U postgres -d postgres
db-shell-admin: dc

# Clean up
clean: command=down -v
clean: dc

clean-all: command=down -v --remove-orphans
clean-all: dc

# Health check
health: command=ps
health: dc

# Restart services
restart: command=restart api
restart: dc

restart-db: command=restart db
restart-db: dc


# Help
help:
	@echo "Available commands:"
	@echo "  build-image     - Build the Docker image"
	@echo "  run             - Start all services"
	@echo "  stop            - Stop all services"
	@echo "  migrate         - Run database migrations"
	@echo "  migrate-revision - Create a new migration (use: make migrate-revision message='your message')"
	@echo "  lint            - Run linting checks"
	@echo "  lint-fix        - Run linting checks and fix issues"
	@echo "  format          - Format code"
	@echo "  tests           - Run tests with fresh test database"
	@echo "  shell           - Open bash shell in api container"
	@echo "  python-shell    - Open Python shell in api container"
	@echo "  db-shell        - Open PostgreSQL shell as ek_user"
	@echo "  db-shell-admin  - Open PostgreSQL shell as admin"
	@echo "  clean           - Stop services and remove volumes"
	@echo "  clean-all       - Stop services, remove volumes and orphaned containers"
	@echo "  health          - Show service status"
	@echo "  restart         - Restart api service"
	@echo "  restart-db      - Restart database service"
	@echo "  help            - Show this help message"
