"use strict";

// Column order must match the <thead> in index.html.
const HISTORY_COLUMNS = ["op", "a", "b", "result", "created_at"];

const GENERIC_ERROR_MESSAGE = "Could not reach the calculator service.";
const HISTORY_ERROR_MESSAGE = "Could not load the calculation history.";
const HISTORY_EMPTY_MESSAGE = "No calculations yet.";
const INVALID_OPERAND_MESSAGE = "Enter a number for both operands.";

function element(id) {
  return document.getElementById(id);
}

function showResult(message, state) {
  const result = element("result");
  result.textContent = message;
  result.dataset.state = state;
}

function showHistoryMessage(message, state) {
  const banner = element("history-message");
  banner.textContent = message;
  banner.dataset.state = state;
  banner.hidden = message === "";
}

/**
 * Convert a form field to a number, treating a blank field as invalid.
 *
 * Number("") is 0, so a blank operand would otherwise be submitted as a
 * legitimate zero and stored in the history.
 */
function parseOperand(rawValue) {
  const trimmed = String(rawValue ?? "").trim();
  return trimmed === "" ? Number.NaN : Number(trimmed);
}

function readFormValues(form) {
  const data = new FormData(form);
  return {
    op: data.get("op"),
    a: parseOperand(data.get("a")),
    b: parseOperand(data.get("b")),
  };
}

function hasValidOperands(payload) {
  return Number.isFinite(payload.a) && Number.isFinite(payload.b);
}

function buildHistoryRow(entry) {
  const row = document.createElement("tr");

  for (const column of HISTORY_COLUMNS) {
    const cell = document.createElement("td");
    // textContent, not innerHTML: stored values are rendered as text.
    cell.textContent = String(entry[column]);
    row.appendChild(cell);
  }

  return row;
}

function renderHistory(entries) {
  const body = element("history-body");
  body.replaceChildren(...entries.map(buildHistoryRow));
  showHistoryMessage(entries.length > 0 ? "" : HISTORY_EMPTY_MESSAGE, "empty");
}

async function loadHistory() {
  const response = await fetch("/history");

  if (!response.ok) {
    throw new Error(`history request failed: ${response.status}`);
  }

  renderHistory(await response.json());
}

async function refreshHistory() {
  try {
    await loadHistory();
  } catch (error) {
    // Reported next to the table so a successful result is not overwritten.
    showHistoryMessage(HISTORY_ERROR_MESSAGE, "error");
  }
}

async function submitCalculation(payload) {
  const response = await fetch("/calculate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  return { ok: response.ok, body: await response.json() };
}

async function handleSubmit(event) {
  event.preventDefault();

  const payload = readFormValues(event.target);

  if (!hasValidOperands(payload)) {
    showResult(INVALID_OPERAND_MESSAGE, "error");
    return;
  }

  let outcome;
  try {
    outcome = await submitCalculation(payload);
  } catch (error) {
    showResult(GENERIC_ERROR_MESSAGE, "error");
    return;
  }

  if (!outcome.ok) {
    showResult(outcome.body.error ?? GENERIC_ERROR_MESSAGE, "error");
    return;
  }

  showResult(`Result: ${outcome.body.result}`, "success");
  await refreshHistory();
}

document.addEventListener("DOMContentLoaded", () => {
  element("calculator-form").addEventListener("submit", handleSubmit);
  refreshHistory();
});
