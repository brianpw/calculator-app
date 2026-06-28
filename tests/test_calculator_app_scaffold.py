import pathlib
import tomllib

import pytest

EXPECTED_ROOT_FILES = frozenset({".gitignore", "pyproject.toml", "README.md", "SPEC.md"})
FORBIDDEN_DIRECTORIES = ("app", "src", "tests", ".github")


def _read(scaffold_path: pathlib.Path, filename: str) -> str:
    return (scaffold_path / filename).read_text(encoding="utf-8")


def test_spec_md_exists_and_is_nonempty(scaffold_path):
    content = _read(scaffold_path, "SPEC.md")
    assert len(content) > 0


def test_spec_md_contains_tech_stack_section(scaffold_path):
    assert "Tech Stack" in _read(scaffold_path, "SPEC.md")


def test_spec_md_contains_api_endpoints_section(scaffold_path):
    assert "API Endpoints" in _read(scaffold_path, "SPEC.md")


def test_spec_md_contains_database_section(scaffold_path):
    assert "Database" in _read(scaffold_path, "SPEC.md")


def test_spec_md_contains_html_page_section(scaffold_path):
    assert "HTML Page" in _read(scaffold_path, "SPEC.md")


def test_spec_md_contains_all_routes(scaffold_path):
    content = _read(scaffold_path, "SPEC.md")
    assert "/calculate" in content
    assert "/history" in content
    assert "GET" in content  # confirms the root GET / route is documented


def test_spec_md_contains_divide_by_zero_error(scaffold_path):
    content = _read(scaffold_path, "SPEC.md")
    assert "division by zero" in content
    assert "400" in content


def test_spec_md_contains_sql_ddl(scaffold_path):
    assert "CREATE TABLE calculations" in _read(scaffold_path, "SPEC.md")


def test_readme_exists(scaffold_path):
    assert (scaffold_path / "README.md").exists()


def test_gitignore_exists(scaffold_path):
    assert (scaffold_path / ".gitignore").exists()


def test_gitignore_excludes_db_files(scaffold_path):
    assert "*.db" in _read(scaffold_path, ".gitignore")


def test_pyproject_toml_exists(scaffold_path):
    assert (scaffold_path / "pyproject.toml").exists()


def test_pyproject_toml_is_valid_toml(scaffold_path):
    raw = (scaffold_path / "pyproject.toml").read_bytes()
    tomllib.loads(raw.decode("utf-8"))  # raises on invalid TOML


def test_pyproject_toml_python_constraint(scaffold_path):
    raw = (scaffold_path / "pyproject.toml").read_bytes()
    data = tomllib.loads(raw.decode("utf-8"))
    assert data["project"]["requires-python"] == ">=3.12"


def test_no_source_code_directories(scaffold_path):
    for name in FORBIDDEN_DIRECTORIES:
        assert not (scaffold_path / name).exists(), f"Unexpected directory found: {name}/"


def test_no_ci_cd_files(scaffold_path):
    assert not (scaffold_path / ".github").exists()


def test_exactly_four_root_files(scaffold_path):
    root_entries = {
        entry.name
        for entry in scaffold_path.iterdir()
        if entry.name != ".git"
    }
    assert root_entries == EXPECTED_ROOT_FILES
