import uuid
from http import HTTPStatus
from api.endpoints import Endpoints
from faker import Faker
from locust import HttpUser, between

fake = Faker()


class QuickPizzaUser(HttpUser):
    abstract = True
    wait_time = between(1, 3)

    def login(self):
        credentials = {
            "username": fake.user_name(),
            "password": fake.password(
                length=12,
                special_chars=True,
                digits=True,
                upper_case=True,
                lower_case=True,
            ),
        }

        with self.client.post(
            Endpoints.USERS, json=credentials, catch_response=True
        ) as resp:
            if resp.status_code != HTTPStatus.CREATED:
                resp.failure(f"register failed: {resp.status_code}")

        with self.client.post(
            Endpoints.LOGIN, json=credentials, catch_response=True
        ) as resp:
            if resp.status_code == HTTPStatus.OK and "token" in resp.json():
                self.client.headers["Authorization"] = f"Token {resp.json()['token']}"
            else:
                resp.failure(f"Login failed: {resp.status_code}")
