from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.domain.errors import (
    DomainError,
    EmailAlreadyInUse,
    NotAllowed,
    NotAuthenticated,
    UserNotFound,
)

# Domain errors know nothing of HTTP; this is the one place they get a status code.
STATUS_CODES: dict[type[DomainError], int] = {
    NotAuthenticated: 401,
    NotAllowed: 403,
    UserNotFound: 404,
    EmailAlreadyInUse: 409,
}


def domain_error_handler(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, DomainError)
    status_code = STATUS_CODES.get(type(exc), 400)
    headers = {"WWW-Authenticate": "Bearer"} if status_code == 401 else None
    return JSONResponse(
        status_code=status_code,
        content={"code": exc.code, "message": exc.message},
        headers=headers,
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainError, domain_error_handler)
