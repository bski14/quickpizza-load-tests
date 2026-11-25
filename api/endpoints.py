from enum import StrEnum


class Endpoints(StrEnum):
    QUOTES = "/api/quotes"
    NAMES = "/api/names"
    USERS = "/api/users"
    LOGIN = "/api/users/token/login"
    PIZZA = "/api/pizza"
    RATINGS = "/api/ratings"
    HEALTH = "/ready"
    ADJECTIVES = "/api/adjectives"
