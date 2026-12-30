from datetime import date, datetime
from uuid import UUID

from sqlalchemy import Date, DateTime, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

# Named explicitly so the repository can recognise a duplicate email by constraint name.
USERS_EMAIL_KEY = "users_email_key"


class UserRow(Base):
    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("email", name=USERS_EMAIL_KEY),)

    id: Mapped[UUID] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    # Stored normalized to lower case, so a plain unique constraint is case-insensitive.
    email: Mapped[str] = mapped_column(Text)
    address: Mapped[str | None] = mapped_column(Text)
    date_of_birth: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
