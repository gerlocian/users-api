from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from app.domain.users import Demographics, User, UserStatus


class CreateUserRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    email: EmailStr
    address: str | None = Field(default=None, max_length=500)
    date_of_birth: date | None = None

    def to_domain(self) -> Demographics:
        return Demographics(
            name=self.name,
            email=self.email,
            address=self.address,
            date_of_birth=self.date_of_birth,
        )


class UserResponse(BaseModel):
    id: UUID
    name: str
    email: str
    address: str | None
    date_of_birth: date | None
    status: UserStatus
    created_at: datetime

    @classmethod
    def from_domain(cls, user: User) -> "UserResponse":
        return cls(
            id=user.id,
            name=user.demographics.name,
            email=user.demographics.email,
            address=user.demographics.address,
            date_of_birth=user.demographics.date_of_birth,
            status=user.status,
            created_at=user.created_at,
        )
