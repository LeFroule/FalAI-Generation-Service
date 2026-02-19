from app.core.metrics import (
    generation_cost_total,
    generation_failed_total,
    generation_requests_total,
    generation_success_total,
)
from app.domain.enums.generation_type.enum import GenerationType
from app.domain.ports.repositories.metrics.metrics_repository import IMetrics


class PrometheusMetrics(IMetrics):
    def generation_requested(self, generation_type: GenerationType) -> None:
        generation_requests_total.labels(generation_type.value).inc()

    def generation_succeeded(self, generation_type: GenerationType) -> None:
        generation_success_total.labels(generation_type.value).inc()

    def generation_failed(self, generation_type: GenerationType) -> None:
        generation_failed_total.labels(generation_type.value).inc()

    def generation_cost(self, cost: float) -> None:
        generation_cost_total.inc(cost)
