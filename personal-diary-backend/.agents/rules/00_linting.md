# Linting & Formatting Standards

All Python code in this project must adhere to the following standards.

## Tools

We use the following tools to enforce these rules:

1.  **Ruff**: Used for both linting and formatting.
    - **Line Length**: 88 characters.
    - **Indent**: 4 spaces.
    - **Quote Style**: Double quotes.
    - **Target Version**: Python 3.10+.
2.  **Mypy**: Used for static type checking.
    - **Strictness**: Strict mode is enabled.
    - **Typed Defs**: All functions must have type hints (arguments and return types).

## Configuration

Configuration is centralized in `personal-diary-backend/pyproject.toml`. Do not create separate config files (like `.flake8` or `mypy.ini`) unless absolutely necessary.

## Commands

When modifying or creating code, ensure you run the following checks (not always, only if long changes):

### Linting
```bash
ruff check . --fix
```

### Formatting
```bash
ruff format .
```

### Type Checking
```bash
mypy .
```
## Naming Standards

- **Variables**: Descriptive names with auxiliary verbs (e.g., `is_active`, `has_permission`).
- **Files**: Lowercase with underscores (snake_case).
- **Exports**: Favor named exports for routes and utilities.

## Coding Style

- **Functional Preference**: Prefer functional programming and declarative style. Avoid classes unless necessary for state encapsulation.
- **Conciseness**: Write concise, technical code.
- **RORO**: Use the Receive an Object, Return an Object pattern where applicable.