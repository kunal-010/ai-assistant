# Project Structure Standards

This project follows a component-based architecture with separation of concerns.

## Directory Structure

We organize code by technical layer within the `src` directory:

- `src/models/`: SQLAlchemy database models.
- `src/schemas/`: Pydantic schemas for data validation and serialization.
- `src/services/`: Business logic and database interactions.
- `src/routers/`: FastAPI route definitions (endpoints).
- `src/core/`: Core functionality (config, security, middleware, errors).

## Responsibilities

### Models (`src/models/`)
- Define database tables using SQLAlchemy.
- Use `UUID` for primary keys.
- Inherit from `src.database.base.Base`.

### Schemas (`src/schemas/`)
- Define Pydantic models for request and response bodies.
- Use `Base` schema for shared fields.
- specific schemas for `Create`, `Update`, and `Response`.

### Services (`src/services/`)
- Encapsulate business logic.
- Perform database operations using `AsyncSession`.
- Do not access `Request` or `Response` objects directly (keep it framework-agnostic where possible).

### Routers (`src/routers/`)
- Define API endpoints.
- Handle HTTP-specific logic (status codes, headers).
- Call services to perform actions.
- Use `APIRouter` and register in `src/main.py`.
