from sqlalchemy import select

from app.dao.base_dao import BaseDao
from app.pojo.job_role_pojo import JobRolePojo


class JobRoleDao(BaseDao[JobRolePojo]):
    pojo_class = JobRolePojo

    def select_by_company_id_and_title(self, company_id: int, title: str) -> JobRolePojo | None:
        statement = select(JobRolePojo).where(JobRolePojo.company_id == company_id, JobRolePojo.title == title)
        return self.db_session.scalar(statement)
