"""Shared paths and helpers. Tests that change data work on a copy; the originals are never written."""
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "app"))  # app.py runs as a script, so its modules import by bare name

B4 = "CL-26-0004802"
D5 = "CL-26-0002263"
Q = "Work out the payable amount on claim {} under the policy terms."
DOCS = ("01_Policy_Wording_Private_Car_v4.pdf", "02_Policy_Wording_Private_Car_v3.pdf", "06_Rate_Tables.xlsx")


@pytest.fixture
def copy_data(tmp_path):
    (tmp_path / "database").mkdir()
    (tmp_path / "documents").mkdir()
    shutil.copy(DATA / "database" / "lanesure_claims.db", tmp_path / "database")
    for name in (*DOCS, "03_Addon_Covers_Wording.pdf"):
        shutil.copy(DATA / "documents" / name, tmp_path / "documents")
    return tmp_path


@pytest.fixture(autouse=True)
def local_scorer_mode(monkeypatch):
    """Existing contract tests use the isolated signed-in scorer interface."""
    monkeypatch.setenv("DESK_MODE", "scorer")
    if "app" in sys.modules:
        monkeypatch.setattr(sys.modules["app"], "MODE", "scorer")
