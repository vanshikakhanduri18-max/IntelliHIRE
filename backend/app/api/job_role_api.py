from app.dao.job_role_dao import JobRoleDao
from app.exception.api_exception import ApiException
from app.exception.question_bank_error_code import QuestionBankErrorCode
from app.pojo.job_role_pojo import JobRolePojo


class JobRoleApi:
    def __init__(self, job_role_dao: JobRoleDao):
        self.job_role_dao = job_role_dao

    def get_check_in_company(self, role_id: int, company_id: int) -> JobRolePojo:
        role = self.job_role_dao.select_by_id(role_id)
        if role is None or role.company_id != company_id:
            raise ApiException(QuestionBankErrorCode.ROLE_NOT_FOUND, role_id=role_id, company_id=company_id)
        return role

    def get_all(self) -> list[JobRolePojo]:
        return self.job_role_dao.select_all()

    def get_or_create(self, company_id: int, title: str) -> JobRolePojo:
        role = self.job_role_dao.select_by_company_id_and_title(company_id, title)
        if role is None:
            role = self.job_role_dao.insert(JobRolePojo(company_id=company_id, title=title))
        return role
