from __future__ import annotations

import abc
from typing import Any, Dict, Optional, Tuple


class IGenerationProvider(abc.ABC):
    @abc.abstractmethod
    async def create_image(self, prompt: str, image_url: Optional[str]) -> Tuple[str, str, str]:
        raise NotImplementedError

    @abc.abstractmethod
    async def create_video(self, prompt: str, image_url: Optional[str]) -> Tuple[str, str, str]:
        raise NotImplementedError

    @abc.abstractmethod
    async def get_status(self, provider_job_id: str, provider_name: str) -> Dict[str, Any]:
        raise NotImplementedError
