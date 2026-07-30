"""Pytest configuration and shared fixtures."""

import asyncio
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings
from app.database import Base, get_db
from app.main import create_app

settings = get_settings()

# Use test database URL if set, otherwise append _test suffix logic via env in CI
test_engine = create_async_engine(settings.database_url, echo=False)
TestSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session", autouse=True)
async def prepare_database() -> AsyncGenerator[None, None]:
    """Create all tables once per test session."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    app = create_app()

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


# --- Auth test fixtures (Phase 3) ---

REGISTER_PAYLOAD = {
    "email": "customer@example.com",
    "password": "SecurePass1",
    "full_name": "Test Customer",
    "consent_data_processing": True,
    "consent_ai_analysis": True,
}


def auth_header(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


@pytest_asyncio.fixture
async def registered_user(client: AsyncClient) -> dict:
    """Register a customer and return tokens + user info."""
    response = await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    assert response.status_code == 201
    tokens = response.json()
    me = await client.get("/api/v1/auth/me", headers=auth_header(tokens["access_token"]))
    assert me.status_code == 200
    return {"tokens": tokens, "user": me.json()}


@pytest_asyncio.fixture
async def admin_user(db_session: AsyncSession) -> dict:
    """Create an admin user directly in the database."""
    from app.core.security import hash_password
    from app.models.enums import UserRole
    from app.repositories.user_repository import UserRepository

    repo = UserRepository(db_session)
    user = await repo.create(
        email="admin@example.com",
        hashed_password=hash_password("AdminPass1"),
        full_name="Admin User",
        role=UserRole.ADMIN,
        consent_data_processing=True,
        consent_ai_analysis=True,
    )
    await db_session.flush()
    return {"id": user.id, "email": user.email, "role": user.role.value}


@pytest_asyncio.fixture
async def admin_tokens(client: AsyncClient, admin_user: dict) -> dict:
    """Login as admin and return tokens."""
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "AdminPass1"},
    )
    assert response.status_code == 200
    return response.json()
