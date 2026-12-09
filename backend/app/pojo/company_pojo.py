from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.pojo.base_pojo import BasePojo


class CompanyPojo(BasePojo):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
