from locust import task

from api.endpoints import Endpoints
from users.base import QuickPizzaUser


class Visitor(QuickPizzaUser):
    """An anonymous visitor who only reads public pages and never signs up."""

    weight = 3

    @task(3)
    def read_quote(self):
        self.client.get(Endpoints.QUOTES)

    @task(2)
    def read_names(self):
        self.client.get(Endpoints.NAMES)

    @task(1)
    def read_adjectives(self):
        self.client.get(Endpoints.ADJECTIVES)
