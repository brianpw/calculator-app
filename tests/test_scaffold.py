"""Tests verifying the calculator-app scaffold files exist and contain required content."""

import tomllib
from pathlib import Path

SCAFFOLD_DIR = Path(__file__).parent.parent / "calculator-app"

SPEC_MD = SCAFFOLD_DIR / "SPEC.md"
README_MD = SCAFFOLD_DIR / "README.md"
GITIGNORE = SCAFFOLD_DIR / ".gitignore"
PYPROJECT_TOML = SCAFFOLD_DIR / "pyproject.toml"


# ---------------------------------------------------------------------------
# File-existence tests
# ---------------------------------------------------------------------------


def test_spec_md_exists():
    assert SPEC_MD.is_file(), f"Expected {SPEC_MD} to exist"


def test_readme_md_exists():
    assert README_MD.is_file(), f"Expected {README_MD} to exist"


def test_gitignore_exists():
    assert GITIGNORE.is_file(), f"Expected {GITIGNORE} to exist"


def test_pyproject_toml_exists():
    assert PYPROJECT_TOML.is_file(), f"Expected {PYPROJECT_TOML} to exist"


# ---------------------------------------------------------------------------
# SPEC.md content tests
# ---------------------------------------------------------------------------


def _spec_text() -> str:
    return SPEC_MD.read_text(encoding="utf-8")


def test_spec_contains_tech_stack():
    text = _spec_text()
    assert "Flask" in text, "SPEC.md must mention Flask"
    assert "sqlite3" in text, "SPEC.md must mention sqlite3"
    assert "Python 3.12" in text, "SPEC.md must mention Python 3.12"


def test_spec_contains_api_endpoints():
    text = _spec_text()
    assert "POST" in text, "SPEC.md must mention POST method"
    assert "/calculate" in text, "SPEC.md must mention /calculate endpoint"
    assert "GET" in text, "SPEC.md must mention GET method"
    assert "/history" in text, "SPEC.md must mention /history endpoint"
    # Root route — present as standalone "/" or in a table cell
    assert "`/`" in text or "| `/`" in text or '| `GET`' in text, (
        "SPEC.md must describe the root GET / route"
    )


def test_spec_contains_divide_by_zero_error():
    text = _spec_text()
    assert "division by zero" in text, "SPEC.md must describe the divide-by-zero error"
    assert "400" in text, "SPEC.md must mention HTTP 400 status for divide-by-zero"


def test_spec_contains_database_schema():
    text = _spec_text()
    assert "CREATE TABLE calculations" in text, "SPEC.md must include the CREATE TABLE statement"
    assert "AUTOINCREMENT" in text, "SPEC.md must include AUTOINCREMENT in the schema"
    assert "created_at" in text, "SPEC.md must include the created_at column"


def test_spec_contains_html_page_description():
    text = _spec_text()
    assert "fetch" in text, "SPEC.md must mention the fetch API for async calls"
    assert "history" in text, "SPEC.md must mention the history table in the HTML page description"


# ---------------------------------------------------------------------------
# README.md content tests
# ---------------------------------------------------------------------------


def test_readme_is_nonempty():
    content = README_MD.read_text(encoding="utf-8")
    assert len(content) >= 50, (
        f"README.md must have at least 50 characters, got {len(content)}"
    )


# ---------------------------------------------------------------------------
# .gitignore content tests
# ---------------------------------------------------------------------------


def test_gitignore_contains_pycache():
    content = GITIGNORE.read_text(encoding="utf-8")
    assert "__pycache__" in content, ".gitignore must include __pycache__"


def test_gitignore_contains_venv():
    content = GITIGNORE.read_text(encoding="utf-8")
    assert "venv" in content, ".gitignore must include venv"


# ---------------------------------------------------------------------------
# pyproject.toml content tests
# ---------------------------------------------------------------------------


def _parsed_pyproject() -> dict:
    return tomllib.loads(PYPROJECT_TOML.read_text(encoding="utf-8"))


def test_pyproject_requires_python_312():
    data = _parsed_pyproject()
    requires_python = data["project"]["requires-python"]
    assert requires_python == ">=3.12", (
        f"requires-python must be '>=3.12', got '{requires_python}'"
    )


def test_pyproject_name():
    content = PYPROJECT_TOML.read_text(encoding="utf-8")
    assert 'name = "calculator-app"' in content, (
        "pyproject.toml must contain name = \"calculator-app\""
    )
