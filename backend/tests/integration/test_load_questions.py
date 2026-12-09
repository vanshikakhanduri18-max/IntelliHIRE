import runpy
import sys
from collections import Counter
from itertools import product
from pathlib import Path

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.config import database
from app.config.dependencies import get_question_bank_dto
from app.model.enums import Difficulty, InterviewRound
from app.pojo.company_pojo import CompanyPojo
from app.pojo.job_role_pojo import JobRolePojo
from app.pojo.question_pojo import QuestionPojo
from app.script.load_questions import read_question_forms

CURATED_DATASET = Path(__file__).resolve().parents[2] / "data" / "questions.csv"
MINIMUM_QUESTIONS_PER_COMBINATION = 20
CSV_HEADER = "company,role,round,difficulty,topic,question_text,source_url\n"
CSV_ROWS = (
    "Amazon,SDE-1,TECHNICAL,EASY,Operating Systems,What is a deadlock?,\n"
    'Amazon,SDE-1,CODING,MEDIUM,Arrays,"Merge two sorted arrays, in place.",https://leetcode.com/problems/merge-sorted-array/\n'
    "Microsoft,Software Engineer,HR,EASY,Motivation,Why Microsoft?,\n"
)


def write_csv(tmp_path: Path, rows: str) -> Path:
    csv_path = tmp_path / "questions.csv"
    csv_path.write_text(CSV_HEADER + rows)
    return csv_path


def load(session_factory: sessionmaker[Session], csv_path: Path) -> int:
    with session_factory() as db_session:
        return get_question_bank_dto(db_session).load_questions(read_question_forms(csv_path))


def count_rows(session_factory: sessionmaker[Session], pojo_class: type) -> int:
    with session_factory() as db_session:
        return db_session.scalar(select(func.count()).select_from(pojo_class))


def test_loading_creates_missing_companies_roles_and_questions(session_factory, tmp_path):
    inserted_count = load(session_factory, write_csv(tmp_path, CSV_ROWS))

    assert inserted_count == 3
    with session_factory() as db_session:
        question = db_session.scalar(select(QuestionPojo).where(QuestionPojo.topic == "Arrays"))
        role = db_session.get(JobRolePojo, question.role_id)
        company = db_session.get(CompanyPojo, question.company_id)
    assert (company.name, role.title, role.company_id) == ("Amazon", "SDE-1", company.id)
    assert (question.round, question.difficulty) == (InterviewRound.CODING, Difficulty.MEDIUM)
    assert question.question_text == "Merge two sorted arrays, in place."


def test_loading_the_same_file_twice_skips_existing_questions(session_factory, tmp_path):
    csv_path = write_csv(tmp_path, CSV_ROWS)
    load(session_factory, csv_path)

    inserted_count = load(session_factory, csv_path)

    assert inserted_count == 0
    assert (count_rows(session_factory, CompanyPojo), count_rows(session_factory, QuestionPojo)) == (2, 3)


def test_loading_reuses_companies_and_roles_that_already_exist(session_factory, question_bank, tmp_path):
    load(session_factory, write_csv(tmp_path, CSV_ROWS))

    with session_factory() as db_session:
        amazon_roles = db_session.scalars(select(JobRolePojo).where(JobRolePojo.company_id == question_bank.company_id))
        assert [role.id for role in amazon_roles] == [question_bank.role_id]


def test_invalid_row_is_reported_with_its_line_number(tmp_path):
    csv_path = write_csv(tmp_path, CSV_ROWS + "Amazon,SDE-1,Technical,EASY,Databases,What is a join?,\n")

    with pytest.raises(ValueError, match="Line 5 of the CSV file is invalid"):
        read_question_forms(csv_path)


def test_command_line_loads_the_given_file_and_reports_new_and_existing_questions(
    session_factory, tmp_path, monkeypatch, capsys
):
    csv_path = write_csv(tmp_path, CSV_ROWS)
    monkeypatch.setattr(database, "session_factory", session_factory)
    monkeypatch.setattr(sys, "argv", ["load_questions", str(csv_path)])
    monkeypatch.delitem(sys.modules, "app.script.load_questions")

    runpy.run_module("app.script.load_questions", run_name="__main__")
    runpy.run_module("app.script.load_questions", run_name="__main__")

    assert capsys.readouterr().out.splitlines() == [
        f"Loaded {csv_path}: 3 questions inserted, 0 already existed",
        f"Loaded {csv_path}: 0 questions inserted, 3 already existed",
    ]


def test_curated_dataset_has_enough_questions_for_every_combination_it_offers():
    forms = read_question_forms(CURATED_DATASET)
    question_counts = Counter((form.company, form.role, form.round, form.difficulty) for form in forms)
    offered_roles = {(form.company, form.role) for form in forms}

    for (company, role), interview_round, difficulty in product(offered_roles, InterviewRound, Difficulty):
        combination = (company, role, interview_round, difficulty)
        assert question_counts[combination] >= MINIMUM_QUESTIONS_PER_COMBINATION, combination


def test_curated_dataset_has_no_duplicate_questions_per_role():
    forms = read_question_forms(CURATED_DATASET)

    question_counts = Counter((form.company, form.role, form.question_text) for form in forms)

    assert [question for question, count in question_counts.items() if count > 1] == []


def test_curated_dataset_loads_completely(session_factory):
    inserted_count = load(session_factory, CURATED_DATASET)

    assert inserted_count == len(read_question_forms(CURATED_DATASET))
