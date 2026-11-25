import random
from http import HTTPStatus

from locust import task

from api.endpoints import Endpoints
from lib.checks import expect_status
from lib.data import random_restrictions
from users.base import QuickPizzaUser


class PizzaFan(QuickPizzaUser):
    """A signed-in visitor: asks for pizzas, rates them, looks at their ratings."""

    def on_start(self):
        self.login()
        self.last_pizza_id = None

    @task(5)
    def get_pizza(self):
        restrictions = random_restrictions()
        with self.client.post(
            Endpoints.PIZZA,
            json=restrictions,
            catch_response=True,
        ) as resp:
            if not expect_status(resp, HTTPStatus.OK):
                return
            body = resp.json()
            if "pizza" not in body:
                resp.failure("response has no pizza")
            elif restrictions.get("mustBeVegetarian") and not body["vegetarian"]:
                resp.failure("asked for a vegetarian pizza, got a meat one")
            else:
                self.last_pizza_id = resp.json()["pizza"]["id"]

    @task(2)
    def rate_pizza(self):
        if self.last_pizza_id is None:
            return

        with self.client.post(
            Endpoints.RATINGS,
            json={"stars": random.randint(1, 5), "pizza_id": self.last_pizza_id},
            catch_response=True,
        ) as resp:
            expect_status(resp, HTTPStatus.CREATED)

    @task(1)
    def list_ratings(self):
        self.client.get(Endpoints.RATINGS)
