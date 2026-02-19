from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from app.domain.enums.generation_type.enum import GenerationType
from app.domain.enums.job_status.enum import JobStatus


@dataclass(slots=True)
class GenerationJob:
    id: int
    user_id: int
    type: GenerationType
    prompt: str
    input_image_url: Optional[str]
    provider: str
    provider_job_id: Optional[str]
    status: JobStatus
    result_url: Optional[str]
    error_message: Optional[str]
    cost: float
    callback_url: Optional[str]
    created_at: datetime
    updated_at: datetime