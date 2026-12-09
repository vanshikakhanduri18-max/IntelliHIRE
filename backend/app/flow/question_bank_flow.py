from app.api.company_api import CompanyApi
from app.api.job_role_api import JobRoleApi
from app.api.question_api import QuestionApi
from app.pojo.question_pojo import QuestionPojo


class QuestionBankFlow:
    def __init__(self, company_api: CompanyApi, job_role_api: JobRoleApi, question_api: QuestionApi):
        self.company_api = company_api
        self.job_role_api = job_role_api
        self.question_api = question_api

    def add_question_if_missing(self, company_name: str, role_title: str, question: QuestionPojo) -> bool:
        company = self.company_api.get_or_create(company_name)
        role = self.job_role_api.get_or_create(company.id, role_title)
        question.company_id = company.id
        question.role_id = role.id
        return self.question_api.create_if_missing(question)
