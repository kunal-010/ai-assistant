import asyncio
import os
import uuid
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text

from src.core.config import settings
from src.core.security import get_password_hash
from src.database.session import get_db
from src.main import app
from src.models.users import User

# Use a separate database for testing
TEST_DB_NAME = "test_personal_diary"
TEST_SQLALCHEMY_DATABASE_URI = (
    f"postgresql+asyncpg://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}"
    f"@{settings.POSTGRES_SERVER}:{settings.POSTGRES_PORT}/{TEST_DB_NAME}"
)


@pytest_asyncio.fixture(loop_scope="session", scope="session", autouse=True)
async def setup_test_db():
    """
    Create the test database and run migrations.
    This fixture runs once per session.
    """
    # 1. Connect to the default 'postgres' database to create the test DB
    default_db_uri = (
        f"postgresql+asyncpg://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}"
        f"@{settings.POSTGRES_SERVER}:{settings.POSTGRES_PORT}/postgres"
    )
    
    engine = create_async_engine(default_db_uri, echo=False)
    
    async with engine.connect() as conn:
        # Terminate existing connections to the test DB if any
        await conn.execute(
            text(f"SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = '{TEST_DB_NAME}'")
        )
        await conn.execute(text("COMMIT")) # End current transaction
        
        # Drop and Create DB
        await conn.execute(text(f"DROP DATABASE IF EXISTS {TEST_DB_NAME}"))
        await conn.execute(text(f"CREATE DATABASE {TEST_DB_NAME}"))
    
    await engine.dispose()

    # 2. Run Alembic Migrations
    # We need to set the sqlalchemy.url in alembic config to the test DB
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", TEST_SQLALCHEMY_DATABASE_URI)
    
    await asyncio.to_thread(command.upgrade, alembic_cfg, "head")

    yield

    # Teardown: Drop the test database
    engine = create_async_engine(default_db_uri, echo=False)
    async with engine.connect() as conn:
        await conn.execute(
            text(f"SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = '{TEST_DB_NAME}'")
        )
        await conn.execute(text("COMMIT"))
        await conn.execute(text(f"DROP DATABASE IF EXISTS {TEST_DB_NAME}"))
    await engine.dispose()


@pytest.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Creates a fresh sqlalchemy session for each test function.
    """
    engine = create_async_engine(TEST_SQLALCHEMY_DATABASE_URI, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        yield session
        # Standard rollback or close would happen here if we used a transaction-per-test strategy
        # For now, we yield the session. Since we don't commit in tests usually, rollback happens on exit.
    
    await engine.dispose()


@pytest.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Create a new FastAPI TestClient that uses the `db_session` fixture
    to override the `get_db` dependency.
    """
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


AUTH_PASSWORD = "password123"


@pytest_asyncio.fixture
async def auth_headers(client: AsyncClient, db_session: AsyncSession) -> dict[str, str]:
    email = f"auth-{uuid.uuid4()}@example.com"
    user = User(
        id=uuid.uuid4(),
        name="Authorized User",
        email=email,
        hashed_password=get_password_hash(AUTH_PASSWORD),
    )
    db_session.add(user)
    await db_session.commit()

    response = await client.post(
        "/auth/login",
        data={"username": email, "password": AUTH_PASSWORD},
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
