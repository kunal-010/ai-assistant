# Personal Diary Backend

This is the backend for the Personal Diary application, built with FastAPI.

## Development Setup

1.  **Create and activate a virtual environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    pip install -r requirements-dev.txt
    ```

3.  **Run the application**:
    ```bash
    fastapi dev src/main.py
    ```

## Environment Configuration

The application uses `pydantic-settings` for configuration.

1.  **Create a `.env` file**:
    ```bash
    cp .env.example .env
    ```
2.  **Update `.env` with your values**.

**Variables**:
- `ENVIRONMENT`: `local`, `dev`, or `prod`.
- `DEBUG`: `true` or `false`.

## Database Migrations

We use **Alembic** for handling database migrations.

### Create a Migration
To generate a new migration script after changing your models:
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply Migrations
To apply pending migrations to the database:
```bash
alembic upgrade head
```

### Revert Migrations
To undo the last migration:
```bash
alembic downgrade -1
```

## Linting and Formatting

We use **Ruff** for linting and formatting, and **Mypy** for static type checking.

### Running Linting
To check for linting errors:
```bash
ruff check .
```
To automatically fix fixable errors:
```bash
ruff check . --fix
```

### Running Formatting
To check for formatting issues:
```bash
ruff format --check .
```
To automatically format code:
```bash
ruff format .
```

### Running Type Checking
To run static type checks:
```bash
mypy .
```

### Pre-commit Hooks
If you want to ensure these checks run before every commit, you can install the pre-commit hooks (requires git initialized):
```bash
pre-commit install
```
