import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_webhook_topup_creates_user_and_increases_balance(client: AsyncClient):
    resp = await client.post(
        "/webhook/topup",
        json={"external_user_id": "webhook-user", "amount": 50},
    )
    assert resp.status_code == 200

    resp2 = await client.post(
        "/iam",
        json={"external_user_id": "webhook-user"},
    )
    assert resp2.status_code == 200
    api_key = resp2.json()["api_key"]

    resp3 = await client.get(
        "/user/me/balance",
        headers={"X-API-Key": api_key},
    )
    assert resp3.status_code == 200
    assert resp3.json()["balance"] == 50
