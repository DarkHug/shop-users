import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SAEnum
from sqlalchemy import String, Boolean, ForeignKey, text, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.enums import UserRole
from src.models.refresh_token import RefreshToken

if TYPE_CHECKING:
    from src.models.oauth import OAuthAccount
    from src.models.roles import Group


class User(Base):
    __tablename__ = 'users'

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    username: Mapped[str | None] = mapped_column(String(50), unique=True, index=True, nullable=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, values_callable=lambda obj: [e.value for e in obj], name='user_role'),
        server_default=UserRole.BUYER.value, nullable=False)
    hashed_password: Mapped[str | None] = mapped_column(String(255), nullable=True)
    password_salt: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=true(), nullable=False)

    group_id: Mapped[int | None] = mapped_column(ForeignKey("groups.id", ondelete="RESTRICT"), nullable=True)
    token_version: Mapped[int] = mapped_column(nullable=False, server_default=text("1"))

    group: Mapped["Group | None"] = relationship(
        back_populates="users",
    )

    verification_code: Mapped["UserCodeVerifications"] = relationship(
        back_populates="user"
    )
    refresh_token: Mapped[list[RefreshToken]] = relationship(
        back_populates="user"
    )
    oauth_accounts: Mapped[list["OAuthAccount"]] = relationship(
        back_populates="user"
    )


class UserCodeVerifications(Base):
    __tablename__ = 'user_code_verifications'

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(10))
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"),
        unique=True,
    )
    user: Mapped["User"] = relationship(back_populates="verification_code")
