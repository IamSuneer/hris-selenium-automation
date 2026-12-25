"""Helpers to load test data from JSON / CSV files in test_data/."""
import csv
import json

from config.config import Config


def load_json(filename: str):
    with open(Config.TEST_DATA_DIR / filename, encoding="utf-8") as f:
        return json.load(f)


def load_csv(filename: str) -> list[dict]:
    with open(Config.TEST_DATA_DIR / filename, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
