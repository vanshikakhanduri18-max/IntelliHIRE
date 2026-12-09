import pytest
from pydantic import ValidationError

from app.model.form.auth_form import LoginForm, RegisterForm
from app.model.form.candidate_profile_form import CandidateProfileForm


def build_register_form(**overrides: object) -> dict:
    return {
        "email": "Asha.Rao@Example.COM",
        "password": "correct-horse-battery",
        "full_name": "  Asha Rao ",
    } | overrides


def test_register_form_lower_cases_the_email_and_trims_the_name():
    form = RegisterForm(**build_register_form())

    assert (form.email, form.full_name) == ("asha.rao@example.com", "Asha Rao")


def test_register_form_keeps_the_password_exactly_as_typed():
    assert RegisterForm(**build_register_form(password="  spaces  ")).password == "  spaces  "


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("email", "not-an-email"),
        ("password", "a" * 7),
        ("password", "a" * 129),
        ("full_name", "   "),
        ("full_name", "a" * 121),
    ],
)
def test_register_form_rejects_invalid_values(field, value):
    with pytest.raises(ValidationError):
        RegisterForm(**build_register_form(**{field: value}))


def test_login_form_lower_cases_the_email():
    assert LoginForm(email="Asha.Rao@Example.COM", password="x").email == "asha.rao@example.com"


def test_profile_form_defaults_to_an_empty_profile():
    form = CandidateProfileForm()

    assert form.experience_years == 0
    assert form.phone is None and form.resume_url is None


def test_profile_form_treats_blank_text_as_not_given():
    form = CandidateProfileForm(phone="", college="   ", resume_url="", skills="")

    assert (form.phone, form.college, form.resume_url, form.skills) == (None, None, None, None)


def test_profile_form_accepts_a_complete_profile():
    form = CandidateProfileForm(
        phone="+91 98765-43210",
        college=" IIT Delhi ",
        graduation_year=2025,
        experience_years=2,
        target_role="SDE-1",
        skills="Python, SQL",
        resume_url="https://example.com/resume.pdf",
    )

    assert (form.college, str(form.resume_url)) == ("IIT Delhi", "https://example.com/resume.pdf")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("phone", "call me"),
        ("phone", "12345"),
        ("graduation_year", 1949),
        ("graduation_year", 2101),
        ("experience_years", -1),
        ("experience_years", 61),
        ("resume_url", "ftp://example.com/resume.pdf"),
        ("resume_url", "not a url"),
        ("resume_url", "https://example.com/" + "a" * 500),
        ("college", "a" * 201),
    ],
)
def test_profile_form_rejects_out_of_range_values(field, value):
    with pytest.raises(ValidationError):
        CandidateProfileForm(**{field: value})
