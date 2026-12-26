"""Loads the local roll card used by the server and tests.

Edit scenarios.yaml if the instructor gives a different card for the viva.
"""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
ROLL_NUMBER = 1552

_scenarios = yaml.safe_load((ROOT / "scenarios.yaml").read_text(encoding="utf-8"))
CARD = _scenarios[ROLL_NUMBER]

CLIENT = str(CARD["client"])
CONSTRAINT = str(CARD["constraint"])
TOKEN_BUDGET = int(CARD["token_budget"])
RATE_LIMIT_PER_MIN = int(CARD["rate_limit_per_min"])
PERSONAL_NOTICE_ID = str(CARD["personal_notice"])
