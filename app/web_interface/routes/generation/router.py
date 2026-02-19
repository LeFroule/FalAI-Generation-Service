from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, AnyHttpUrl

from app.application.use_cases.generation.generation_create.use_case import CreateGenerationJobUseCase, \
    CreateGenerationCommand
from app.application.use_cases.generation.generation_get.use_case import GetJobForUserUseCase, GetJobStatusQuery

from app.domain.enums.generation_type.enum import GenerationType
from app.domain.entities.user.entities import User
from app.domain.enums.job_status.enum import JobStatus
from app.domain.errors import DomainError, JobNotFound, NotEnoughBalance
from app.domain.ports.repositories.provider.provider_repository import IGenerationProvider
from app.domain.ports.repositories.task_queue.task_queue_repository import IBackgroundTaskQueue
from app.domain.ports.uow import IUnitOfWork
from app.domain.ports.repositories.metrics.metrics_repository import IMetrics
from app.infrastructure.provider import ProviderManagerAdapter
from app.infrastructure.task_queue import InProcessBackgroundTaskQueue
from app.infrastructure.metrics import PrometheusMetrics
from app.web_interface.dependencies import get_current_user, get_uow


router = APIRouter(tags=["generation"])


def get_provider() -> IGenerationProvider:
    return ProviderManagerAdapter()


def get_task_queue() -> IBackgroundTaskQueue:
    return InProcessBackgroundTaskQueue()


def get_metrics() -> IMetrics:
    return PrometheusMetrics()

class GenerationBaseRequest(BaseModel):
    prompt: str = Field(..., description="Текстовый промпт")
    input_image_url: Optional[AnyHttpUrl] = Field(
        None, description="URL изображения для image-to-image или image-to-video"
    )
    callback_url: Optional[AnyHttpUrl] = Field(
        None, description="URL для вебхука по завершению задачи"
    )


class GenerationCreateResponse(BaseModel):
    job_id: int
    status: JobStatus


class GenerationStatusResponse(BaseModel):
    id: int
    type: GenerationType
    status: JobStatus
    result_url: Optional[AnyHttpUrl] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime


@router.post("/generate/image", response_model=GenerationCreateResponse)
async def generate_image(
    body: GenerationBaseRequest,
    current_user: User = Depends(get_current_user),
    uow: IUnitOfWork = Depends(get_uow),
    provider: IGenerationProvider = Depends(get_provider),
    task_queue: IBackgroundTaskQueue = Depends(get_task_queue),
    metrics: IMetrics = Depends(get_metrics),
) -> GenerationCreateResponse:
    try:
        result = await CreateGenerationJobUseCase().execute(
            uow=uow,
            provider=provider,
            task_queue=task_queue,
            metrics=metrics,
            cmd=CreateGenerationCommand(
                user=current_user,
                generation_type=GenerationType.image,
                prompt=body.prompt,
                input_image_url=str(body.input_image_url) if body.input_image_url else None,
                callback_url=str(body.callback_url) if body.callback_url else None,
                cost=1,
            ),
        )
        return GenerationCreateResponse(job_id=result.job_id, status=result.status)
    except NotEnoughBalance as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except DomainError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post("/generate/video", response_model=GenerationCreateResponse)
async def generate_video(
    body: GenerationBaseRequest,
    current_user: User = Depends(get_current_user),
    uow: IUnitOfWork = Depends(get_uow),
    provider: IGenerationProvider = Depends(get_provider),
    task_queue: IBackgroundTaskQueue = Depends(get_task_queue),
    metrics: IMetrics = Depends(get_metrics),
) -> GenerationCreateResponse:
    try:
        result = await CreateGenerationJobUseCase().execute(
            uow=uow,
            provider=provider,
            task_queue=task_queue,
            metrics=metrics,
            cmd=CreateGenerationCommand(
                user=current_user,
                generation_type=GenerationType.video,
                prompt=body.prompt,
                input_image_url=str(body.input_image_url) if body.input_image_url else None,
                callback_url=str(body.callback_url) if body.callback_url else None,
                cost=2,
            ),
        )
        return GenerationCreateResponse(job_id=result.job_id, status=result.status)
    except NotEnoughBalance as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except DomainError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/jobs/{job_id}", response_model=GenerationStatusResponse)
async def get_job_status(
    job_id: int,
    current_user: User = Depends(get_current_user),
    uow: IUnitOfWork = Depends(get_uow),
) -> GenerationStatusResponse:
    try:
        result = await GetJobForUserUseCase().execute(
            uow=uow,
            query=GetJobStatusQuery(user_id=current_user.id, job_id=job_id),
        )
        job = result.job
        return GenerationStatusResponse(
            id=job.id,
            type=job.type,
            status=job.status,
            result_url=job.result_url,
            error_message=job.error_message,
            created_at=job.created_at,
            updated_at=job.updated_at,
        )
    except JobNotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
