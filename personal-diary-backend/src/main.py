from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from src.core.auth import require_authentication
from src.core.config import settings
from src.core.dependencies import DbSessionDependency
from src.core.errors import register_exception_handlers
from src.core.middleware import AuthContextMiddleware, RequestLogMiddleware
from src.routers import auth_routes, journal_entries, users
from src.worker.manager import worker_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Start the background worker
    await worker_manager.start_all()
    yield
    # Shutdown: Stop the background worker
    await worker_manager.stop_all()


app = FastAPI(
    title="Personal Diary",
    debug=settings.DEBUG,
    dependencies=[Depends(require_authentication)],
    lifespan=lifespan,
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
async def health_check(db: DbSessionDependency) -> dict[str, str]:
    # Verify DB connection
    await db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
