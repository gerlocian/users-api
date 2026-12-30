from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class Caller:
    """Who is making a request: the calling Application and, when signed in, the User
    and their Session. Every field is None for an anonymous caller."""

    application_id: UUID | None = None
    user_id: UUID | None = None
    session_id: UUID | None = None

    @property
    def is_anonymous(self) -> bool:
        return self.user_id is None
