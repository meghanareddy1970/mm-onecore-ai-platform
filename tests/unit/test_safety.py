# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import sys

import pytest

from app.tools import enforce_db_safety


def test_enforce_db_safety_non_prod_db(tmp_path) -> None:
    # A database that is not named bookings.db or is not at the project root should never be blocked
    db_path = tmp_path / "test.db"
    # This should not raise SystemExit
    enforce_db_safety(db_path)


def test_enforce_db_safety_prod_db_in_test(tmp_path, monkeypatch) -> None:
    # Under test execution context (pytest is running), bookings.db in a simulated project root
    # should be allowed (not exit) because is_testing is True
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pyproject.toml").touch()
    db_path = tmp_path / "bookings.db"

    # Under pytest, this should not exit
    enforce_db_safety(db_path)


def test_enforce_db_safety_prod_db_standalone_blocked(tmp_path, monkeypatch) -> None:
    # Standalone script context (not pytest or uvicorn, and FORCE_PROD_DB not set)
    # We mock sys.argv[0] to not contain pytest or uvicorn, and clear environment variables.
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pyproject.toml").touch()
    db_path = tmp_path / "bookings.db"

    monkeypatch.setattr(sys, "argv", ["debug_script.py"])
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    monkeypatch.delenv("FORCE_PROD_DB", raising=False)

    # Calling enforce_db_safety on the production database path in a standalone context should call sys.exit(1)
    with pytest.raises(SystemExit) as excinfo:
        enforce_db_safety(db_path)
    assert excinfo.value.code == 1


def test_enforce_db_safety_prod_db_standalone_forced(tmp_path, monkeypatch) -> None:
    # Standalone script context but FORCE_PROD_DB=1 is set. It should bypass the safety check.
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pyproject.toml").touch()
    db_path = tmp_path / "bookings.db"

    monkeypatch.setattr(sys, "argv", ["debug_script.py"])
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    monkeypatch.setenv("FORCE_PROD_DB", "1")

    # This should not raise SystemExit
    enforce_db_safety(db_path)
