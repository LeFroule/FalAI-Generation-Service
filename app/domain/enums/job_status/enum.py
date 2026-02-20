from enum import StrEnum


class JobStatus(StrEnum):
    created = "created"
    queued = "queued"
    processing = "processing"
    completed = "completed"
    failed = "failed"