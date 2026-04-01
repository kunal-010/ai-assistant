import sys
from pathlib import Path

from fastapi import Depends, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

# Ensure `src.*` imports work even when running `python src/main.py`.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.core.auth import require_authentication
from src.core.config import settings
from src.core.errors import register_exception_handlers
from src.core.middleware import AuthContextMiddleware, RequestLogMiddleware
from src.database.session import get_db
from src.routers import auth_routes, journal_entries, users

app = FastAPI(
    title="Personal Diary",
    debug=settings.DEBUG,
    dependencies=[Depends(require_authentication)],
)

# Register Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestLogMiddleware)
app.add_middleware(AuthContextMiddleware)

# Register Exception Handlers
register_exception_handlers(app)

# Register Routers
app.include_router(auth_routes.router)
app.include_router(users.router)
app.include_router(journal_entries.router)

@app.get("/")
def read_root() -> dict:
    return {
        "Hello": "World",
        "Environment": settings.ENVIRONMENT,
        "Debug": settings.DEBUG,
    }

@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check(db: AsyncSession = Depends(get_db)) -> dict:
    # Verify DB connection
    await db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
