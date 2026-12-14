"""Shared pytest fixtures and import path setup."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from src.data_cleaning import clean_dataset
from src.data_loader import load_dataset


@pytest.fixture(scope="module")
def cleaned():
    return clean_dataset(load_dataset())


@pytest.fixture(scope="module")
def raw():
    return load_dataset()
