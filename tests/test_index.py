"""Tests for the HTML frontend served at GET /."""

import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

from calculator.app import create_app

# The operations the dropdown must offer, per the spec.
EXPECTED_OPERATIONS = ["add", "subtract", "multiply", "divide"]

APP_JS_PATH = (
    Path(__file__).resolve().parent.parent / "calculator" / "static" / "app.js"
)


def js_function_body(source, name):
    """Return the body of the named JavaScript function.

    Scoping assertions to one function is what separates "this token exists
    somewhere in the file" from "this function does this". There is no DOM
    harness in scope, so the script is read as text; brace matching keeps
    that reading structural rather than dependent on exact formatting.
    """
    signature = re.search(rf"function\s+{name}\s*\([^)]*\)\s*{{", source)
    assert signature is not None, f"app.js defines no function {name}"

    depth = 0
    for index in range(signature.end() - 1, len(source)):
        if source[index] == "{":
            depth += 1
        elif source[index] == "}":
            depth -= 1
            if depth == 0:
                return source[signature.end() : index]

    raise AssertionError(f"unbalanced braces in function {name}")


class MarkupIndex(HTMLParser):
    """Collect the parts of the page the acceptance criteria care about.

    Parsing rather than substring matching means an assertion cannot pass on
    text that merely appears somewhere in the document.
    """

    def __init__(self):
        super().__init__()
        self.number_inputs = []
        self.select_ids = []
        self.option_values = []
        self.button_labels = []
        self.script_sources = []
        self.element_ids = []
        self.label_targets = []
        self._open_tag = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self._open_tag = tag

        if "id" in attributes:
            self.element_ids.append(attributes["id"])

        if tag == "input" and attributes.get("type") == "number":
            self.number_inputs.append(attributes)
        elif tag == "select":
            self.select_ids.append(attributes.get("id"))
        elif tag == "option":
            self.option_values.append(attributes.get("value"))
        elif tag == "script" and "src" in attributes:
            self.script_sources.append(attributes["src"])
        elif tag == "label" and "for" in attributes:
            self.label_targets.append(attributes["for"])

    def handle_data(self, data):
        if self._open_tag == "button" and data.strip():
            self.button_labels.append(data.strip())


@pytest.fixture
def client(tmp_path):
    """Provide a test client backed by a temporary database."""
    app = create_app(
        {"DATABASE": str(tmp_path / "calculator.db"), "TESTING": True}
    )
    return app.test_client()


@pytest.fixture
def index_response(client):
    """Fetch the index page once per test."""
    return client.get("/")


@pytest.fixture
def markup(index_response):
    """Provide the parsed index page."""
    parser = MarkupIndex()
    parser.feed(index_response.get_data(as_text=True))
    return parser


@pytest.fixture
def app_js_source():
    """Provide the frontend script as text."""
    return APP_JS_PATH.read_text(encoding="utf-8")


def test_index_returns_200_html(index_response):
    """The root path serves an HTML document."""
    assert index_response.status_code == 200
    assert "text/html" in index_response.headers["Content-Type"]


def test_index_has_two_number_inputs(markup):
    """The form collects exactly two numeric operands."""
    assert len(markup.number_inputs) == 2


def test_index_number_inputs_are_labelled(markup):
    """A label points at each operand input."""
    input_ids = [field.get("id") for field in markup.number_inputs]

    assert all(input_ids)
    assert len(set(input_ids)) == 2
    assert set(input_ids) <= set(markup.label_targets)


def test_index_has_a_single_operation_select(markup):
    """One dropdown drives the operation choice."""
    assert len(markup.select_ids) == 1


def test_index_select_offers_exactly_the_spec_operations(markup):
    """The dropdown lists the four supported operations and nothing else."""
    assert markup.option_values == EXPECTED_OPERATIONS


def test_index_has_calculate_submit_button(markup):
    """The form is submitted by a button labelled Calculate."""
    assert "Calculate" in markup.button_labels


def test_index_contains_history_table_element(markup):
    """The page provides a container for the rendered history."""
    assert "history-table" in markup.element_ids
    assert "history-body" in markup.element_ids


def test_index_references_the_frontend_script(markup):
    """The page loads static/app.js."""
    assert any(
        source.endswith("static/app.js") for source in markup.script_sources
    )


def test_static_app_js_is_served(client):
    """The referenced script is reachable."""
    assert client.get("/static/app.js").status_code == 200


def test_app_js_posts_to_calculate(app_js_source):
    """One request in the submit path targets /calculate with POST."""
    body = js_function_body(app_js_source, "submitCalculation")

    assert re.search(r'fetch\(\s*"/calculate"', body)
    assert re.search(r'method:\s*"POST"', body)
    assert body.count("fetch(") == 1


def test_app_js_fetches_history(app_js_source):
    """The history loader requests /history."""
    body = js_function_body(app_js_source, "loadHistory")

    assert re.search(r'fetch\(\s*"/history"\s*\)', body)


def test_app_js_prevents_default_form_submission(app_js_source):
    """The submit handler stops the browser reloading the page."""
    body = js_function_body(app_js_source, "handleSubmit")

    assert re.search(r"\.preventDefault\(\)", body)


def test_app_js_treats_a_blank_operand_as_invalid(app_js_source):
    """Blank operands are rejected rather than coerced to zero.

    Number("") is 0, so reading the field with Number alone would submit a
    calculation the user never entered.
    """
    parse_body = js_function_body(app_js_source, "parseOperand")
    read_body = js_function_body(app_js_source, "readFormValues")

    assert re.search(r'==\s*""|""\s*==', parse_body)
    assert "Number.NaN" in parse_body
    assert read_body.count("parseOperand(") == 2
    assert "Number(data.get(" not in read_body


def test_app_js_blocks_submission_of_invalid_operands(app_js_source):
    """The submit handler validates operands before posting them."""
    validator_body = js_function_body(app_js_source, "hasValidOperands")
    submit_body = js_function_body(app_js_source, "handleSubmit")

    assert "Number.isFinite(payload.a)" in validator_body
    assert "Number.isFinite(payload.b)" in validator_body
    assert "hasValidOperands(" in submit_body
    assert submit_body.index("hasValidOperands(") < submit_body.index(
        "submitCalculation("
    )


def test_app_js_reports_history_failures_outside_the_result(app_js_source):
    """A failed history refresh must not overwrite a successful result."""
    refresh_body = js_function_body(app_js_source, "refreshHistory")

    assert "showHistoryMessage(HISTORY_ERROR_MESSAGE" in refresh_body
    assert "showResult(" not in refresh_body


def test_index_history_message_starts_hidden(index_response):
    """The empty-history notice does not flash before /history resolves."""
    markup = index_response.get_data(as_text=True)

    assert 'id="history-message"' in markup
    assert "hidden" in markup.split('id="history-message"')[1].split(">")[0]


def test_index_does_not_create_database(tmp_path):
    """Serving the page has no filesystem side effect."""
    database_path = tmp_path / "calculator.db"
    app = create_app({"DATABASE": str(database_path), "TESTING": True})

    assert app.test_client().get("/").status_code == 200
    assert not database_path.exists()
