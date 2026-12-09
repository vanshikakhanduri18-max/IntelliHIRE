from http import HTTPStatus

from fastapi.testclient import TestClient
from httpx import Response

from tests.support.auth_client import AuthClient, bearer_headers

INTERVIEWS_URL = "/api/interviews"


class InterviewClient:
    def __init__(self, api_client: TestClient, access_token: str):
        self.api_client = api_client
        self.headers = bearer_headers(access_token)

    def as_candidate(self, email: str) -> "InterviewClient":
        return InterviewClient(self.api_client, AuthClient(self.api_client).register_and_login(email))

    def get_setup_options(self) -> Response:
        return self.api_client.get(f"{INTERVIEWS_URL}/setup-options")

    def create_session(self, form: dict) -> Response:
        return self.api_client.post(INTERVIEWS_URL, json=form, headers=self.headers)

    def get_history(self, **query: int) -> Response:
        return self.api_client.get(INTERVIEWS_URL, params=query, headers=self.headers)

    def get_session(self, session_id: int) -> Response:
        return self.api_client.get(f"{INTERVIEWS_URL}/{session_id}", headers=self.headers)

    def start_session(self, session_id: int) -> Response:
        return self.api_client.post(f"{INTERVIEWS_URL}/{session_id}/start", headers=self.headers)

    def get_current_question(self, session_id: int) -> Response:
        return self.api_client.get(f"{INTERVIEWS_URL}/{session_id}/current-question", headers=self.headers)

    def submit_answer(self, session_id: int, question_id: int, answer_text: str | None) -> Response:
        form = {"question_id": question_id, "answer_text": answer_text}
        return self.api_client.post(f"{INTERVIEWS_URL}/{session_id}/answers", json=form, headers=self.headers)

    def end_session(self, session_id: int) -> Response:
        return self.api_client.post(f"{INTERVIEWS_URL}/{session_id}/end", headers=self.headers)

    def create_started_session(self, form: dict) -> dict:
        created = self.create_session(form)
        assert created.status_code == HTTPStatus.CREATED, created.text
        started = self.start_session(created.json()["id"])
        assert started.status_code == HTTPStatus.OK, started.text
        return started.json()

    def answer_current_question(self, session_id: int, answer_text: str | None) -> Response:
        current_question = self.get_current_question(session_id)
        assert current_question.status_code == HTTPStatus.OK, current_question.text
        return self.submit_answer(session_id, current_question.json()["question_id"], answer_text)
