from http import HTTPStatus

from fastapi.testclient import TestClient
from httpx import Response

AUTH_URL = "/api/auth"
PROFILES_URL = "/api/candidate-profiles"
PASSWORD = "correct-horse-battery"


def bearer_headers(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


class AuthClient:
    def __init__(self, api_client: TestClient):
        self.api_client = api_client

    def register(self, email: str, password: str = PASSWORD, full_name: str = "Test Candidate") -> Response:
        form = {"email": email, "password": password, "full_name": full_name}
        return self.api_client.post(f"{AUTH_URL}/register", json=form)

    def login(self, email: str, password: str = PASSWORD) -> Response:
        return self.api_client.post(f"{AUTH_URL}/login", json={"email": email, "password": password})

    def get_me(self, access_token: str) -> Response:
        return self.api_client.get(f"{AUTH_URL}/me", headers=bearer_headers(access_token))

    def get_my_profile(self, access_token: str) -> Response:
        return self.api_client.get(f"{PROFILES_URL}/me", headers=bearer_headers(access_token))

    def save_my_profile(self, access_token: str, form: dict) -> Response:
        return self.api_client.put(f"{PROFILES_URL}/me", json=form, headers=bearer_headers(access_token))

    def register_and_login(self, email: str) -> str:
        registered = self.register(email)
        assert registered.status_code == HTTPStatus.CREATED, registered.text
        logged_in = self.login(email)
        assert logged_in.status_code == HTTPStatus.OK, logged_in.text
        return logged_in.json()["access_token"]
