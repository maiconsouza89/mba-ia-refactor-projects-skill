"""Erros de domínio. Os models sinalizam falha lançando estes erros, nunca com status HTTP."""


class DomainError(Exception):
    pass


class ValidationError(DomainError):
    pass


class NotFoundError(DomainError):
    pass


class ConflictError(DomainError):
    pass


class UnauthorizedError(DomainError):
    pass
