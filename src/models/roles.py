import re
from typing import List, TYPE_CHECKING

from sqlalchemy import CheckConstraint, Column, ForeignKey, String, Table
from sqlalchemy.orm import Mapped, mapped_column, validates, relationship

from src.models.base import Base

if TYPE_CHECKING:
    from src.models.users import User

PERMISSION_CODE_PATTERN = r"^[a-z0-9_]+:[a-z0-9_]+$"


group_permissions = Table(
    "group_permissions",
    Base.metadata,
    Column("group_id", ForeignKey("groups.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
)


class Group(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    users: Mapped[List["User"]] = relationship(back_populates="group", passive_deletes=True)
    permissions: Mapped[List["Permission"]] = relationship(secondary=group_permissions)


class Permission(Base):
    __tablename__ = "permissions"
    __table_args__ = (
        CheckConstraint(
            f"code ~ '{PERMISSION_CODE_PATTERN}'",
            name="check_permission_code_format",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)  # object:action -> product:delete

    @validates("code")
    def validate_code(self, key, value: str) -> str:
        if not re.fullmatch(PERMISSION_CODE_PATTERN, value):
            raise ValueError(
                f"Неверный формат правила '{value}'. Ожидается 'object:action'"
            )
        return value