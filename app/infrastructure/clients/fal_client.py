from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, Optional, Tuple

import httpx

from app.core.config import get_settings


logger = logging.getLogger(__name__)
settings = get_settings()


class FalClient:
    """
    Клиент Fal.ai с ретраями на сетевые ошибки и 5xx.
    Для упрощения предполагаем следующие контракты:
    - image:      POST /fal-ai/image -> {"request_id": "..."}
    - video:      POST /fal-ai/video -> {"request_id": "..."}
    - status: GET /fal-ai/status/{request_id} -> {"status": "...", "result": {"url": "..."}}
    В реальном проекте это место настраивается под конкретную модель (wan-25-preview и т.п.).
    """

    def __init__(self, name: str, endpoint: str):
        self.name = name
        self.endpoint = endpoint
        self._client = httpx.AsyncClient(
            base_url=str(settings.fal_base_url),
            headers={"Authorization": f"Key {settings.fal_api_key}"},
            timeout=10.0,
        )

    async def _request_with_retry(
        self,
        method: str,
        url: str,
        *,
        json: Optional[Dict[str, Any]] = None,
        max_attempts: int = 3,
        base_delay: float = 0.5,
    ) -> httpx.Response:
        last_exc: Optional[Exception] = None
        for attempt in range(1, max_attempts + 1):
            try:
                resp = await self._client.request(method, url, json=json)
                if resp.status_code >= 500:
                    raise httpx.HTTPStatusError(
                        f"Fal server error {resp.status_code}",
                        request=resp.request,
                        response=resp,
                    )
                return resp
            except (httpx.RequestError, httpx.HTTPStatusError) as exc:
                last_exc = exc
                logger.warning(
                    "Fal request error on %s %s (attempt %s/%s): %s",
                    method,
                    url,
                    attempt,
                    max_attempts,
                    exc,
                )
                if attempt == max_attempts:
                    break
                await asyncio.sleep(base_delay * attempt)
        assert last_exc is not None
        raise last_exc

    async def create_image(self, prompt: str, image_url: Optional[str]) -> Tuple[str, str]:
        if not image_url:
            raise ValueError("image_url is required for image generation with FlowEdit")

        payload: Dict[str, Any] = {
            "image_url": image_url,
            "source_prompt": prompt,
            "target_prompt": prompt,
        }

        logger.info("Fal create_image called via provider=%s, endpoint=%s", self.name, self.endpoint)
        resp = await self._request_with_retry("POST", f"/{self.endpoint}", json=payload)
        try:
            resp.raise_for_status()
        except httpx.HTTPStatusError:
            logger.error(
                "Fal create_image failed: status=%s endpoint=%s response=%s",
                resp.status_code,
                self.endpoint,
                resp.text,
            )
            raise
        data = resp.json()
        request_id = data.get("request_id")
        if not request_id:
            raise ValueError(f"Fal did not return request_id. endpoint={self.endpoint}, response={data}")
        return request_id, "queued"

    async def create_video(
        self, prompt: str, image_url: Optional[str]
    ) -> Tuple[str, str]:
        if not image_url:
            raise ValueError("image_url is required for image-to-video generation")

        payload: Dict[str, Any] = {
            "prompt": prompt,
            "image_url": image_url,
            "resolution": "480p",
            "duration": "5",
        }

        logger.info("Fal create_video called via provider=%s, endpoint=%s", self.name, self.endpoint)
        resp = await self._request_with_retry("POST", f"/{self.endpoint}", json=payload)
        try:
            resp.raise_for_status()
        except httpx.HTTPStatusError:
            logger.error(
                "Fal create_video failed: status=%s endpoint=%s response=%s",
                resp.status_code,
                self.endpoint,
                resp.text,
            )
            raise
        data = resp.json()
        request_id = data.get("request_id")
        if not request_id:
            raise ValueError(f"Fal did not return request_id. endpoint={self.endpoint}, response={data}")
        return request_id, "queued"

    async def get_status(self, provider_job_id: str) -> Dict[str, Any]:
        logger.info(
            "Fal get_status called, job_id=%s, endpoint=%s",
            provider_job_id,
            self.endpoint,
        )
        if not provider_job_id:
            raise ValueError(f"provider_job_id is empty for endpoint={self.endpoint}")
        status_resp = await self._request_with_retry(
            "GET", f"/{self.endpoint}/requests/{provider_job_id}/status"
        )
        try:
            status_resp.raise_for_status()
        except httpx.HTTPStatusError:
            logger.error(
                "Fal get_status failed: status=%s endpoint=%s job_id=%s response=%s",
                status_resp.status_code,
                self.endpoint,
                provider_job_id,
                status_resp.text,
            )
            raise
        status_data = status_resp.json()
        queue_status = status_data.get("status", "IN_PROGRESS")

        if queue_status != "COMPLETED":
            return {"status": queue_status, "result_url": None}

        result_resp = await self._request_with_retry(
            "GET", f"/{self.endpoint}/requests/{provider_job_id}"
        )
        try:
            result_resp.raise_for_status()
        except httpx.HTTPStatusError:
            logger.error(
                "Fal get_result failed: status=%s endpoint=%s job_id=%s response=%s",
                result_resp.status_code,
                self.endpoint,
                provider_job_id,
                result_resp.text,
            )
            raise
        data = result_resp.json()

        if "video" in data:
            file_info = data["video"]
        elif "image" in data:
            file_info = data["image"]
        else:
            file_info = {}
        result_url = file_info.get("url")

        return {"status": "completed", "result_url": result_url}


class ProviderManager:
    def __init__(self) -> None:
        self.image_provider = FalClient("image", settings.image_endpoint)
        self.video_provider = FalClient("video", settings.video_endpoint)

    async def _with_fallback(self, provider: FalClient, fn_name: str, *args, **kwargs):
        last_exc: Optional[Exception] = None
        try:
            fn = getattr(provider, fn_name)
            return await fn(*args, **kwargs), provider.endpoint
        except httpx.RequestError as exc:
            last_exc = exc
            logger.error(
                "Provider %s failed due to network error: %s",
                provider.name,
                exc,
            )
        if last_exc:
            raise last_exc
        raise RuntimeError("No providers configured")

    async def create_image(self, prompt: str, image_url: Optional[str]):
        (job_id, initial_status), provider_name = await self._with_fallback(
            self.image_provider, "create_image", prompt, image_url
        )
        return job_id, initial_status, provider_name

    async def create_video(self, prompt: str, image_url: Optional[str]):
        (job_id, initial_status), provider_name = await self._with_fallback(
            self.video_provider, "create_video", prompt, image_url
        )
        return job_id, initial_status, provider_name

    async def get_status(self, provider_job_id: str, provider_name: str):
        if settings.image_endpoint in provider_name:
            provider = self.image_provider
        elif settings.video_endpoint in provider_name:
            provider = self.video_provider
        else:
            provider = self.video_provider
        status = await provider.get_status(provider_job_id)
        return status


provider_manager = ProviderManager()

