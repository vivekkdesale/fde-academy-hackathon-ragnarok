"""Fixtures for the B4 tests. Written from the brief and data/ only, not from the implementation."""
import csv
import importlib
import os
import shutil
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
APP_DIR = ROOT / "app"
DATA = ROOT / "data"


def _load_client(data_dir):
    """Import the app afresh against data_dir. LLM_CHAIN is empty: an amount must not need a model."""
    from fastapi.testclient import TestClient

    os.environ["DATA_DIR"] = str(data_dir)
    os.environ["LLM_CHAIN"] = ""
    os.environ.pop("LLM_MOCK", None)
    for name, module in list(sys.modules.items()):
        if str(getattr(module, "__file__", "") or "").startswith(str(APP_DIR) + os.sep):
            del sys.modules[name]
    if str(APP_DIR) not in sys.path:
        sys.path.insert(0, str(APP_DIR))
    return TestClient(importlib.import_module("app").app)


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(DATA))  # restores the variable after the test
    monkeypatch.setenv("LLM_CHAIN", "")
    return _load_client(DATA)


class DataCopy:
    """A private copy of data/ that a test may change. Changes go to the .db and the CSV."""

    def __init__(self, path):
        self.path = path

    def update(self, table, key, key_value, **changes):
        db = sqlite3.connect(self.path / "database" / "lanesure_claims.db")
        with db:
            sets = ", ".join(f"{c} = ?" for c in changes)
            done = db.execute(f"UPDATE {table} SET {sets} WHERE {key} = ?", [*changes.values(), key_value])
            assert done.rowcount >= 1, f"no row changed in {table}"
        db.close()
        file = self.path / "database" / "csv" / f"{table}.csv"
        with open(file, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            if row[key] == str(key_value):
                row.update({c: str(v) for c, v in changes.items()})
        with open(file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

    def query(self, sql, *args):
        db = sqlite3.connect(self.path / "database" / "lanesure_claims.db")
        try:
            return db.execute(sql, args).fetchall()
        finally:
            db.close()

    def client(self):
        return _load_client(self.path)


@pytest.fixture
def data_copy(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(DATA))
    monkeypatch.setenv("LLM_CHAIN", "")
    shutil.copytree(DATA, tmp_path / "data")
    return DataCopy(tmp_path / "data")
