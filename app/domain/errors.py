class DomainError(Exception):
    """A business rule refused the request. `code` is stable and machine-readable."""

    code = "domain_error"
    message = "The request was refused."

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.message)
        self.message = message or self.message


class NotAuthenticated(DomainError):
    code = "not_authenticated"
    message = "Sign In is required."


class NotAllowed(DomainError):
    code = "not_allowed"
    message = "You are not allowed to do this."


class UserNotFound(DomainError):
    code = "user_not_found"
    message = "No User has that id."


class EmailAlreadyInUse(DomainError):
    code = "email_already_in_use"
    message = "Another User already has that email."
