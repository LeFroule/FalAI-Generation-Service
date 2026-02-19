import pytest

from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.models.generation_job.models import DBGenerationJob
from app.infrastructure.db.models.user.models import DBUser
from app.infrastructure import tasks
from app.infrastructure.clients.fal_client import provider_manager


@pytest.mark.asyncio
async def test_generate_image_flow(client: AsyncClient, user: DBUser, monkeypatch):
    monkeypatch.setattr(tasks, "enqueue_job", lambda job_id: None)

    async def _fake_create_image(prompt: str, image_url: str):
        return "test_job_id", "queued", "fal-primary"

    monkeypatch.setattr(provider_manager, "create_image", _fake_create_image)

    headers = {"X-API-Key": user["api_key"]}
    resp = await client.post(
        "/generate/image",
        json={"prompt": "test"},
        headers=headers,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "job_id" in body

    job_id = body["job_id"]
    resp2 = await client.get(f"/jobs/{job_id}", headers=headers)
    assert resp2.status_code == 200


@pytest.mark.asyncio
async def test_generate_image_unauthorized(client: AsyncClient):
    resp = await client.post(
        "/generate/image",
        json={"prompt": "test"},
        headers={"X-API-Key": "invalid"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_generate_image_not_enough_balance(client: AsyncClient, user: dict, session: AsyncSession, monkeypatch):
    monkeypatch.setattr(tasks, "enqueue_job", lambda job_id: None)

    db_user = (
        await session.execute(
            select(DBUser).where(DBUser.external_id == user["external_user_id"])
        )
    ).scalar_one()
    db_user.balance = 0
    await session.commit()

    async def _fake_create_image(prompt: str, image_url: str):
        return "test_job_id", "queued", "fal-primary"

    monkeypatch.setattr(provider_manager, "create_image", _fake_create_image)

    resp = await client.post(
        "/generate/image",
        json={"prompt": "test"},
        headers={"X-API-Key": user["api_key"]},
    )
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Not enough balance"


@pytest.mark.asyncio
async def test_generate_image_debits_balance_and_saves_provider_job_id(
    client: AsyncClient, user: dict, session: AsyncSession, monkeypatch
):
    monkeypatch.setattr(tasks, "enqueue_job", lambda job_id: None)

    async def _fake_create_image(prompt: str, image_url: str):
        return "provider-123", "queued", "fal-primary"

    monkeypatch.setattr(provider_manager, "create_image", _fake_create_image)

    db_user = (
        await session.execute(
            select(DBUser).where(DBUser.external_id == user["external_user_id"])
        )
    ).scalar_one()
    start_balance = db_user.balance
    resp = await client.post(
        "/generate/image",
        json={"prompt": "test", "input_image_url": "https://example.com/test.png"},
        headers={"X-API-Key": user["api_key"]},
    )
    assert resp.status_code == 200
    job_id = resp.json()["job_id"]

    await session.refresh(db_user)
    assert db_user.balance == start_balance - 1

    db_job = await session.get(DBGenerationJob, job_id)
    assert db_job is not None
    assert db_job.provider_job_id == "provider-123"
