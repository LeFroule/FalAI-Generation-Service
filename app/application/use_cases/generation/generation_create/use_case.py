from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, UTC
from typing import Optional

from app.domain.entities.generation.entities import GenerationJob
from app.domain.entities.user.entities import User
from app.domain.enums.generation_type.enum import GenerationType
from app.domain.enums.job_status.enum import JobStatus
from app.domain.errors import NotEnoughBalance
from app.domain.ports.repositories.metrics.metrics_repository import IMetrics
from app.domain.ports.repositories.provider.provider_repository import IGenerationProvider
from app.domain.ports.repositories.task_queue.task_queue_repository import IBackgroundTaskQueue
from app.domain.ports.uow import IUnitOfWork


@dataclass(slots=True)
class CreateGenerationCommand:
    user: User
    generation_type: GenerationType
    prompt: str
    input_image_url: Optional[str]
    callback_url: Optional[str]
    cost: int


@dataclass(slots=True)
class CreateGenerationResult:
    job_id: int
    status: JobStatus


class CreateGenerationJobUseCase:
    async def execute(
        self,
        *,
        uow: IUnitOfWork,
        provider: IGenerationProvider,
        task_queue: IBackgroundTaskQueue,
        metrics: IMetrics,
        cmd: CreateGenerationCommand,
    ) -> CreateGenerationResult:
        metrics.generation_requested(cmd.generation_type)
        if cmd.user.balance < cmd.cost:
            raise NotEnoughBalance("Not enough balance")

        async with uow:
            await uow.users.update_balance(cmd.user.id, cmd.user.balance - cmd.cost)

            job = GenerationJob(
                id=0,
                user_id=cmd.user.id,
                type=cmd.generation_type,
                prompt=cmd.prompt,
                input_image_url=cmd.input_image_url,
                provider="",
                provider_job_id=None,
                status=JobStatus.created,
                result_url=None,
                error_message=None,
                cost=float(cmd.cost),
                callback_url=cmd.callback_url,
                created_at=datetime.now(UTC),
                updated_at=datetime.now(UTC),
            )
            job = await uow.jobs.add(job)

            if cmd.generation_type == GenerationType.image:
                provider_job_id, initial_status, provider_name = await provider.create_image(
                    prompt=cmd.prompt,
                    image_url=cmd.input_image_url,
                )
            else:
                provider_job_id, initial_status, provider_name = await provider.create_video(
                    prompt=cmd.prompt,
                    image_url=cmd.input_image_url,
                )

            new_status = JobStatus.queued if initial_status == "queued" else JobStatus.processing
            await uow.jobs.set_provider_data(
                job_id=job.id,
                provider_job_id=provider_job_id,
                status=new_status,
                provider=provider_name,
            )

            await uow.commit()

        task_queue.enqueue_process_job(job.id)
        return CreateGenerationResult(job_id=job.id, status=new_status)
