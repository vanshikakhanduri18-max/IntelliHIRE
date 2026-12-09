from sqlalchemy import select

from app.dao.base_dao import BaseDao
from app.pojo.company_pojo import CompanyPojo


class CompanyDao(BaseDao[CompanyPojo]):
    pojo_class = CompanyPojo

    def select_by_name(self, name: str) -> CompanyPojo | None:
        return self.db_session.scalar(select(CompanyPojo).where(CompanyPojo.name == name))
