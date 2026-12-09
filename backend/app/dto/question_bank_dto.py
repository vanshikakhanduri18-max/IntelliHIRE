from sqlalchemy.orm import Session

from app.flow.question_bank_flow import QuestionBankFlow
from app.helper.conversion_helper import to_question_pojo
from app.model.form.question_bank_form import QuestionForm
from app.util.transaction_util import transactional


class QuestionBankDto:
    def __init__(self, db_session: Session, question_bank_flow: QuestionBankFlow):
        self.db_session = db_session
        self.question_bank_flow = question_bank_flow

    @transactional
    def load_questions(self, forms: list[QuestionForm]) -> int:
        added = [self._add_question_if_missing(form) for form in forms]
        return added.count(True)

    def _add_question_if_missing(self, form: QuestionForm) -> bool:
        return self.question_bank_flow.add_question_if_missing(form.company, form.role, to_question_pojo(form))
