from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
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
    # Walk the class hierarchy so a subclass inherits its parent's status code.
    status_code = next((STATUS_CODES[c] for c in type(exc).__mro__ if c in STATUS_CODES), 400)
    headers = {"WWW-Authenticate": "Bearer"} if status_code == 401 else None
    return JSONResponse(
        status_code=status_code,
        content={"code": exc.code, "message": exc.message},
        headers=headers,
    )


def validation_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Malformed requests get the same shape as every other error, plus which fields."""
    assert isinstance(exc, RequestValidationError)
    errors = [
        # loc is e.g. ("body", "email") or ("path", "user_id"); the first part is where.
        {"field": ".".join(str(part) for part in error["loc"][1:]), "message": error["msg"]}
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={"code": "invalid_request", "message": "The request is invalid.", "errors": errors},
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainError, domain_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
