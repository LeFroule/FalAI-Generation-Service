from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

from app.domain.ports.repositories.provider.provider_repository import IGenerationProvider
from app.infrastructure.clients.fal_client import provider_manager


class ProviderManagerAdapter(IGenerationProvider):
    async def create_image(
        self, prompt: str, image_url: Optional[str]
    ) -> Tuple[str, str, str]:
        return await provider_manager.create_image(prompt=prompt, image_url=image_url)

    async def create_video(
        self, prompt: str, image_url: Optional[str]
    ) -> Tuple[str, str, str]:
        return await provider_manager.create_video(prompt=prompt, image_url=image_url)

    async def get_status(self, provider_job_id: str, provider_name: str) -> Dict[str, Any]:
        return await provider_manager.get_status(provider_job_id, provider_name)
