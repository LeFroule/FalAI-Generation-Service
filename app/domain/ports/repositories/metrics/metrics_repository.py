from __future__ import annotations

import abc

from app.domain.enums.generation_type.enum import GenerationType


class IMetrics(abc.ABC):
    @abc.abstractmethod
    def generation_requested(self, generation_type: GenerationType) -> None:
        raise NotImplementedError

    @abc.abstractmethod
    def generation_succeeded(self, generation_type: GenerationType) -> None:
        raise NotImplementedError

    @abc.abstractmethod
    def generation_failed(self, generation_type: GenerationType) -> None:
        raise NotImplementedError

    @abc.abstractmethod
    def generation_cost(self, cost: float) -> None:
        raise NotImplementedError
