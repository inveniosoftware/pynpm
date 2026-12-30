# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: BSD-3-Clause

"""Check that package license metadata matches the project license."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_pyproject_license_matches_project_license():
    """The pyproject file and package metadata use the BSD license."""
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")

    assert "SPDX-License-Identifier: BSD-3-Clause" in pyproject
    assert "SPDX-License-Identifier: MIT" not in pyproject
    assert 'license = "BSD-3-Clause"' in pyproject
    assert "Revised BSD License" in license_text
