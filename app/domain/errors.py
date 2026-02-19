class DomainError(Exception):
    pass


class NotEnoughBalance(DomainError):
    pass


class JobNotFound(DomainError):
    pass


class Unauthorized(DomainError):
    pass


class UpstreamProviderError(DomainError):
    pass
