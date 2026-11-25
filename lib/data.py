import json
import random
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(name: str):
    return json.loads((DATA_DIR / name).read_text())


RESTRICTION = load_json("restrictions.json")


def random_restrictions():
    return random.choice(RESTRICTION)
