from __future__ import annotations

from datetime import datetime, UTC
from typing import Optional

from sqlalchemy import (
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.domain.enums.generation_type.enum import GenerationType
from app.domain.enums.job_status.enum import JobStatus
from app.infrastructure.db.models.user.models import DBUser


class DBGenerationJob(Base):
    __tablename__ = "generation_job"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    type: Mapped[GenerationType] = mapped_column(Enum(GenerationType), nullable=False)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    input_image_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    provider_job_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    status: Mapped[JobStatus] = mapped_column(
        Enum(JobStatus),
        default=JobStatus.created,
        nullable=False,
    )
    result_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cost: Mapped[float] = mapped_column(Float, default=0.0)
    callback_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.now(UTC))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.now(UTC),
        onupdate=datetime.now(UTC),
    )

    user: Mapped[DBUser] = relationship("DBUser", back_populates="jobs")
