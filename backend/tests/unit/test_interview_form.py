import pytest
from pydantic import ValidationError

from app.model.form.interview_form import AnswerForm, InterviewSessionForm, SessionHistoryForm


def build_session_form(**overrides: object) -> dict:
    form = {
        "company_id": 1,
        "role_id": 1,
        "round": "TECHNICAL",
        "difficulty": "EASY",
        "duration_minutes": 15,
        "max_questions": 5,
    }
    return form | overrides


@pytest.mark.parametrize(("duration_minutes", "max_questions"), [(15, 5), (30, 10), (60, 20)])
def test_session_form_accepts_the_question_limit_of_each_duration(duration_minutes, max_questions):
    form = InterviewSessionForm(**build_session_form(duration_minutes=duration_minutes, max_questions=max_questions))

    assert (form.duration_minutes, form.max_questions) == (duration_minutes, max_questions)


@pytest.mark.parametrize(("duration_minutes", "allowed_questions"), [(15, 5), (30, 10), (60, 20)])
def test_session_form_rejects_more_questions_than_the_duration_allows(duration_minutes, allowed_questions):
    form = build_session_form(duration_minutes=duration_minutes, max_questions=allowed_questions + 1)
    expected_message = f"{duration_minutes}-minute interview allows at most {allowed_questions} questions"

    with pytest.raises(ValidationError, match=expected_message):
        InterviewSessionForm(**form)


@pytest.mark.parametrize("duration_minutes", [0, 10, 20, 45, 90])
def test_session_form_rejects_unsupported_durations(duration_minutes):
    with pytest.raises(ValidationError):
        InterviewSessionForm(**build_session_form(duration_minutes=duration_minutes))


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("company_id", 0),
        ("role_id", -1),
        ("max_questions", 0),
        ("round", "technical"),
        ("round", "MANAGERIAL"),
        ("difficulty", "VERY_HARD"),
    ],
)
def test_session_form_rejects_invalid_values(field, value):
    with pytest.raises(ValidationError):
        InterviewSessionForm(**build_session_form(**{field: value}))


def test_answer_form_strips_surrounding_whitespace():
    assert AnswerForm(question_id=1, answer_text="  my answer  ").answer_text == "my answer"


def test_answer_form_allows_missing_answer_to_skip_question():
    assert AnswerForm(question_id=1).answer_text is None


def test_answer_form_rejects_answers_above_the_length_limit():
    with pytest.raises(ValidationError):
        AnswerForm(question_id=1, answer_text="a" * 10_001)


def test_history_form_defaults_to_first_page():
    form = SessionHistoryForm()

    assert (form.page_number, form.page_size) == (1, 20)


@pytest.mark.parametrize(("field", "value"), [("page_number", 0), ("page_size", 0), ("page_size", 101)])
def test_history_form_rejects_out_of_range_paging(field, value):
    with pytest.raises(ValidationError):
        SessionHistoryForm(**{field: value})
