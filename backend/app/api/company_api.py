from app.dao.company_dao import CompanyDao
from app.exception.api_exception import ApiException
from app.exception.question_bank_error_code import QuestionBankErrorCode
from app.pojo.company_pojo import CompanyPojo


class CompanyApi:
    def __init__(self, company_dao: CompanyDao):
        self.company_dao = company_dao

    def get_check(self, company_id: int) -> CompanyPojo:
        company = self.company_dao.select_by_id(company_id)
        if company is None:
            raise ApiException(QuestionBankErrorCode.COMPANY_NOT_FOUND, company_id=company_id)
        return company

    def get_all(self) -> list[CompanyPojo]:
        return self.company_dao.select_all()

    def get_or_create(self, name: str) -> CompanyPojo:
        company = self.company_dao.select_by_name(name)
        if company is None:
            company = self.company_dao.insert(CompanyPojo(name=name))
        return company
