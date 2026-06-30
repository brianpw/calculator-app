"use strict";

const CALCULATE_URL = "/calculate";
const HISTORY_URL = "/history";

async function postJson(url, body) {
    const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
    });
    const data = await response.json();
    return { ok: response.ok, data };
}

function showResult(message) {
    document.getElementById("result").textContent = message;
}

async function loadHistory() {
    const response = await fetch(HISTORY_URL);
    const rows = await response.json();
    const tbody = document.querySelector("#history tbody");
    tbody.innerHTML = "";
    for (const row of rows) {
        const tr = document.createElement("tr");
        for (const key of ["id", "op", "a", "b", "result", "created_at"]) {
            const td = document.createElement("td");
            td.textContent = row[key];
            tr.appendChild(td);
        }
        tbody.appendChild(tr);
    }
}

async function handleSubmit(event) {
    event.preventDefault();
    const body = {
        op: document.getElementById("operation").value,
        a: Number(document.getElementById("operand-a").value),
        b: Number(document.getElementById("operand-b").value),
    };

    const { ok, data } = await postJson(CALCULATE_URL, body);
    if (ok) {
        showResult(`Result: ${data.result}`);
        await loadHistory();
    } else {
        showResult(`Error: ${data.error}`);
    }
}

document.getElementById("calc-form").addEventListener("submit", handleSubmit);
loadHistory();
