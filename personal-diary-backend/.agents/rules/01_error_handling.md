# Error Handling Standards

This document outlines the standards for error handling in the Personal Diary backend. All new code must adhere to these rules.

## Logic Flow Standards

1.  **Guard Clauses**: Handle preconditions and invalid states early.
2.  **Early Returns**: Use early returns to avoid deeply nested `if` statements.
3.  **Happy Path Last**: Place the main logic (happy path) at the end of the function.
4.  **No Else**: Avoid unnecessary `else` statements; use the if-return pattern.

## Core Principles

1.  **Use Custom Exceptions**: Do not raise generic `Exception` or raw `HTTPException` in business logic. Use the exceptions defined in `src.core.exceptions`.
2.  **Centralized Handling**: Let exceptions bubble up to the global exception handlers defined in `src.core.errors`.
3.  **No Stack Traces**: Never expose stack traces in API responses. They are for logs only.
4.  **Structured Responses**: All error responses must follow the standard format:
    ```json
    {
      "status": "error",
      "message": "Human readable message",
      "error_code": "MACHINE_READABLE_CODE",
      "details": { ... }
    }
    ```

## Available Exceptions

Service code should raise these exceptions:

-   `NotFoundException`: Resource not found (404).
-   `PermissionDeniedException`: User does not have permission (403).
-   `ValidationException`: Data invalid (422).
-   `AuthenticationException`: Authentication failed (401).
-   `ServiceUnavailableException`: External service down (503).
-   `AppException`: Generic application error (500 or custom).

## Logging

-   Use `logger.error()` for 5xx errors.
-   Use `logger.warning()` for 4xx errors (client errors).
-   Always include the `url` and `request_id` (via middleware) in logs.
-   **Never** log sensitive data (passwords, tokens).

## Example Usage

```python
from src.core.exceptions import NotFoundException

def get_item(item_id: str):
    item = db.find(item_id)
    if not item:
        raise NotFoundException(message=f"Item {item_id} not found")
    return item
```
