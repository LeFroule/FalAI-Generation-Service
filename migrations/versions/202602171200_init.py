"""Initial schema

Revision ID: 202602171200
Revises:
Create Date: 2026-02-17 12:00:00

"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "202602171200"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    job_status_enum = sa.Enum(
        "created",
        "queued",
        "processing",
        "completed",
        "failed",
        name="jobstatus",
    )
    generation_type_enum = sa.Enum(
        "image",
        "video",
        name="generationtype",
    )

    job_status_enum.create(op.get_bind(), checkfirst=True)
    generation_type_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "user",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("external_id", sa.String(length=64), nullable=False, unique=True),
        sa.Column("api_key", sa.String(length=64), nullable=False, unique=True),
        sa.Column("balance", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("callback_url", sa.String(length=255), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_id", "user", ["id"])
    op.create_index("ix_users_external_id", "user", ["external_id"])
    op.create_index("ix_users_api_key", "user", ["api_key"])

    op.create_table(
        "generation_job",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user.id"), nullable=False),
        sa.Column("type", generation_type_enum, nullable=False),
        sa.Column("prompt", sa.Text(), nullable=False),
        sa.Column("input_image_url", sa.String(length=255), nullable=True),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("provider_job_id", sa.String(length=128), nullable=True),
        sa.Column("status", job_status_enum, nullable=False, server_default="created"),
        sa.Column("result_url", sa.String(length=255), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("cost", sa.Float(), nullable=False, server_default="0"),
        sa.Column("callback_url", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_generation_jobs_id", "generation_job", ["id"])

    op.create_table(
        "webhook_deliveries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "job_id",
            sa.Integer(),
            sa.ForeignKey("generation_job.id"),
            nullable=False,
        ),
        sa.Column("target_url", sa.String(length=255), nullable=False),
        sa.Column("attempt", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("success", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("last_status_code", sa.Integer(), nullable=True),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("webhook_deliveries")
    op.drop_table("generation_job")
    op.drop_index("ix_users_api_key", table_name="user")
    op.drop_index("ix_users_external_id", table_name="user")
    op.drop_index("ix_users_id", table_name="user")
    op.drop_table("user")

    job_status_enum = sa.Enum(
        "created",
        "queued",
        "processing",
        "completed",
        "failed",
        name="jobstatus",
    )
    generation_type_enum = sa.Enum(
        "image",
        "video",
        name="generationtype",
    )
    job_status_enum.drop(op.get_bind(), checkfirst=True)
    generation_type_enum.drop(op.get_bind(), checkfirst=True)

