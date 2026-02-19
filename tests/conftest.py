from typing import AsyncGenerator, Any
import pytest_asyncio

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from typing import AsyncGenerator, Any

import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession

from app.main import app
from app.core.database import Base, get_session

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test_test.db"
test_engine = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)
TestSessionLocal = async_sessionmaker(bind=test_engine, expire_on_commit=False, class_=AsyncSession)


async def override_get_session() -> AsyncGenerator[AsyncSession | Any, Any]:
    async with TestSessionLocal() as session:
        yield session


@pytest_asyncio.fixture(scope="session", autouse=True)
async def prepare_db():
    app.dependency_overrides[get_session] = override_get_session
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest_asyncio.fixture()
async def session() -> AsyncGenerator[AsyncSession | Any, Any]:
    async with TestSessionLocal() as s:
        yield s


@pytest_asyncio.fixture()
async def client() -> AsyncGenerator[AsyncSession | Any, Any]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest_asyncio.fixture()
async def user(client: AsyncClient) -> dict:
    external_user_id = "test-user"
    resp = await client.post("/iam", json={"external_user_id": external_user_id})
    assert resp.status_code == 200
    api_key = resp.json()["api_key"]

    resp2 = await client.post(
        "/webhook/topup",
        json={"external_user_id": external_user_id, "amount": 100},
    )
    assert resp2.status_code == 200

    return {"external_user_id": external_user_id, "api_key": api_key}
