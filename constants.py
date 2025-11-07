"""App-level constants."""

import os
from typing import Union, Dict


SupportedValue = Union[str, int, float, bool, list, dict]
NestedDict = Dict[str, SupportedValue]


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "appdata")
os.makedirs(DATA_DIR, exist_ok=True)

MODEL_FILE = os.path.join(DATA_DIR, "model.json")


DEFAULT_VALUES = {
    "String": "",
    "Integer": 0,
    "Decimal": 0.0,
    "True/False": False,
    "List": [],
    "Key-value": {},
}
