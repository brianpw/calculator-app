import pathlib
import subprocess

import pytest

CALCULATOR_APP_REPO_URL = "https://github.com/brianpw/calculator-app.git"


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--scaffold-path",
        action="store",
        default=None,
        help="Path to a cloned calculator-app scaffold repo",
    )


@pytest.fixture
def scaffold_path(request: pytest.FixtureRequest, tmp_path: pathlib.Path) -> pathlib.Path:
    cli_path = request.config.getoption("--scaffold-path")
    if cli_path is not None:
        return pathlib.Path(cli_path)
    clone_target = tmp_path / "calculator-app"
    subprocess.run(
        ["git", "clone", CALCULATOR_APP_REPO_URL, str(clone_target)],
        check=True,
    )
    return clone_target
