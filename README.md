# Personal Todo API

A modern, scalable REST API for managing personal todo items with user authentication, built with FastAPI and PostgreSQL.

## 🚀 Features

- **User Authentication**: Secure JWT-based authentication with refresh tokens
- **Todo Management**: Full CRUD operations for todo items
- **User Registration & Login**: Complete user management system
- **Due Date Support**: Set and filter todos by due dates
- **Completion Status**: Mark todos as completed/incomplete
- **Caching**: Redis integration for improved performance
- **Database Migrations**: Alembic for database schema management
- **API Documentation**: Auto-generated OpenAPI/Swagger documentation
- **Docker Support**: Complete containerization with Docker Compose
- **Testing**: Comprehensive test suite with pytest
- **Code Quality**: Linting and formatting with Ruff

## 🛠 Tech Stack

### Backend
- **Python 3.11+** - Core programming language
- **FastAPI** - Modern, fast web framework for building APIs
- **SQLModel** - SQL databases in Python, designed for simplicity, compatibility, and robustness
- **PostgreSQL** - Primary database
- **Redis** - Caching layer
- **Alembic** - Database migration tool
- **Pydantic** - Data validation and settings management
- **JWT** - JSON Web Tokens for authentication
- **Passlib** - Password hashing utilities

### Development & DevOps
- **Docker & Docker Compose** - Containerization
- **UV** - Fast Python package installer and resolver
- **Ruff** - Fast Python linter and formatter
- **Pytest** - Testing framework
- **Pre-commit** - Git hooks for code quality

## 📋 Prerequisites

- Docker and Docker Compose
- Make (optional, for using Makefile commands)

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/saamo24/personal-todo.git
cd personal-todo
```

### 2. Environment Configuration

Create a `.env` file in the project root
OR copy the `.env.exmple`

```bash
cp .env.example .env
```

```bash
# Database Configuration
POSTGRES_USER=todo_user
POSTGRES_PASSWORD=secure_password
POSTGRES_DB=todo_db
POSTGRES_HOST=db
POSTGRES_PORT=5432

# JWT Configuration
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
ALGORITHM=HS256

# Admin Configuration
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin_password

# App Configuration
DEBUG=false
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO

# Redis Configuration
REDIS_URL=redis://redis:6379/0
```

### 3. Start the Application

Using Docker Compose:

```bash
# Start all services
docker compose up -d

# Or using Makefile
make run
```

### 4. Run Database Migrations

```bash
# Using Docker Compose
docker compose run --rm api uv run alembic upgrade head

# Or using Makefile
make migrate
```

## 📖 Usage

### API Documentation

Once the application is running, you can access:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### Authentication

#### Register a New User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "first_name": "John",
    "last_name": "Doe",
    "password": "secure_password"
  }'
```

#### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "secure_password"
  }'
```

#### Using the Access Token

```bash
# Replace YOUR_ACCESS_TOKEN with the token from login response
curl -X GET "http://localhost:8000/api/v1/todo/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Todo Operations

#### Create a Todo

```bash
curl -X POST "http://localhost:8000/api/v1/todo/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project documentation",
    "description": "Write comprehensive README and API docs",
    "due_date": "2024-12-31"
  }'
```

#### List Todos

```bash
# Get all todos
curl -X GET "http://localhost:8000/api/v1/todo/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Filter by completion status
curl -X GET "http://localhost:8000/api/v1/todo/?completed=false" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Filter by due date
curl -X GET "http://localhost:8000/api/v1/todo/?due_date=2024-12-31" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### Update a Todo

```bash
curl -X PUT "http://localhost:8000/api/v1/todo/TODO_ID" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Updated title",
    "description": "Updated description",
    "is_completed": true
  }'
```

#### Mark Todo as Completed

```bash
curl -X POST "http://localhost:8000/api/v1/todo/TODO_ID/set-is-completed" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### Delete a Todo

```bash
curl -X DELETE "http://localhost:8000/api/v1/todo/TODO_ID" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `POSTGRES_USER` | PostgreSQL username | Required |
| `POSTGRES_PASSWORD` | PostgreSQL password | Required |
| `POSTGRES_DB` | PostgreSQL database name | Required |
| `POSTGRES_HOST` | PostgreSQL host | Required |
| `POSTGRES_PORT` | PostgreSQL port | 5432 |
| `SECRET_KEY` | JWT secret key | Required |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token expiration | 60 |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token expiration | 7 |
| `REDIS_URL` | Redis connection URL | redis://localhost:6379/0 |
| `DEBUG` | Debug mode | false |
| `LOG_LEVEL` | Logging level | INFO |

### Database Configuration

The application uses PostgreSQL as the primary database with Alembic for migrations. Database tables are automatically created on startup.

### Redis Configuration

Redis is used for caching to improve API performance. The cache service is integrated into the todo service layer.

## 🧪 Testing

### Run Tests

```bash
# Run all tests
make tests
```

### Test Database

The test suite automatically:
- Creates a separate test database
- Runs migrations
- Executes tests
- Cleans up the test database

### Manual Testing

```bash
# Start services
make run

# Run tests
make run-tests

# Stop services
make stop
```

## 🛠 Development

### Available Make Commands

```bash
# Service Management
make run              # Start all services
make stop             # Stop all services
make restart          # Restart API service
make health           # Show service status

# Database Management
make migrate          # Run database migrations
make migrate-revision # Create new migration (use: make migrate-revision message='your message')
make db-shell         # Open PostgreSQL shell
make db-shell-admin   # Open PostgreSQL shell as admin

# Code Quality
make lint             # Run linting checks
make lint-fix         # Run linting checks and fix issues
make format           # Format code

# Testing
make tests            # Run tests with fresh test database
make tests-coverage   # Run tests with coverage report
make quick-test       # Quick test run

# Development Helpers
make shell            # Open bash shell in API container
make python-shell     # Open Python shell in API container

# Cleanup
make clean            # Stop services and remove volumes
make clean-all        # Stop services, remove volumes and orphaned containers

# Help
make help             # Show all available commands
```

### Code Quality

The project uses Ruff for linting and formatting:

```bash
# Check code quality
make lint

# Fix linting issues
make lint-fix

# Format code
make format
```

### Database Migrations

Create new migrations:

```bash
make migrate-revision message="Add new field to todos table"
```

Apply migrations:

```bash
make migrate
```

## 🐳 Docker

### Build and Run

```bash
# Build the Docker image
make build-image

# Start all services
make run

# Stop services
make stop
```

### Development with Docker

```bash
# Access API container shell
make shell

# Access Python shell in container
make python-shell

# Run commands in container
docker compose run --rm api uv run <command>
```

## 📁 Project Structure

```
personal-todo/
├── alembic/                 # Database migrations
├── app/
│   ├── core/               # Core functionality (auth, config, db)
│   ├── models/             # SQLModel database models
│   ├── repository/         # Data access layer
│   ├── routes/             # API route handlers
│   ├── schemas/            # Pydantic schemas
│   ├── service/            # Business logic layer
│   └── main.py             # FastAPI application
├── tests/                  # Test suite
├── docker-compose.yml      # Docker services configuration
├── Dockerfile              # API container definition
├── Makefile               # Development commands
├── pyproject.toml         # Python dependencies and configuration
└── pytest.ini            # Test configuration
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`make tests`)
5. Run linting (`make lint`)
6. Commit your changes (`git commit -m 'Add some amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Development Guidelines

- Follow PEP 8 style guidelines
- Write tests for new features
- Update documentation as needed
- Use meaningful commit messages
- Ensure all tests pass before submitting PR

---
