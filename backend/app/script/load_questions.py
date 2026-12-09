import argparse
import csv
from pathlib import Path

from pydantic import ValidationError

from app.config.database import session_factory
from app.config.dependencies import get_question_bank_dto
from app.model.form.question_bank_form import QuestionForm


def read_question_forms(csv_path: Path) -> list[QuestionForm]:
    with csv_path.open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        return [_to_question_form(row, reader.line_num) for row in reader]


def load_questions(csv_path: Path) -> None:
    forms = read_question_forms(csv_path)
    with session_factory() as db_session:
        inserted_count = get_question_bank_dto(db_session).load_questions(forms)
    print(f"Loaded {csv_path}: {inserted_count} questions inserted, {len(forms) - inserted_count} already existed")


def _to_question_form(row: dict[str, str], line_number: int) -> QuestionForm:
    try:
        return QuestionForm.model_validate({column: value or None for column, value in row.items()})
    except ValidationError as error:
        raise ValueError(f"Line {line_number} of the CSV file is invalid: {error}") from error


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load interview questions from a CSV file into the database")
    parser.add_argument("csv_path", type=Path)
    load_questions(parser.parse_args().csv_path)
