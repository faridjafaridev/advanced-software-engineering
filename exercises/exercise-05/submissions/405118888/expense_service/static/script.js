const $ = (selector) => document.querySelector(selector);
const number = (amount) => amount.toLocaleString("en");

async function send(method, path, data) {
  const response = await fetch(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: data && JSON.stringify(data),
  });
  if (response.status === 204) return null;
  const answer = await response.json();
  if (!response.ok) {
    throw new Error(typeof answer.detail === "string" ? answer.detail : "please check the form");
  }
  return answer;
}

function element(tag, text, className = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = className;
  return node;
}

function line(left, right) {
  const li = element("li", "", "line");
  li.append(element("span", left), element("span", right));
  return li;
}

function expenseLines(expense, people) {
  const { title, amount, paid_by, shared_by } = expense;
  const count = shared_by.length;
  // like "3 x 300,000" on a shop receipt, when the amount divides evenly
  const share = amount % count === 0 ? `${count} x ${number(amount / count)}` : `${count} people`;
  const lines = [
    line(title, number(amount)),
    element("li", `${share}, paid by ${paid_by}`, "detail"),
  ];
  if (count < people.length) lines.push(element("li", `for ${shared_by.join(", ")}`, "detail"));
  return lines;
}

function showTrip({ people, expenses }) {
  const now = new Date();
  $("#date").textContent = now.toLocaleDateString("en-GB");
  $("#time").textContent = now.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  $("#people").textContent = people.join(", ") || "Nobody yet";
  $("#expenses").replaceChildren(...expenses.flatMap((expense) => expenseLines(expense, people)));
  $("#count").textContent = expenses.length;
  $("#total").textContent = number(expenses.reduce((sum, expense) => sum + expense.amount, 0));

  $("#expense-form").payer.replaceChildren(...people.map((name) => new Option(name, name)));
  $("#shared").replaceChildren(...people.map((name) => {
    const label = document.createElement("label");
    const box = document.createElement("input");
    box.type = "checkbox";
    box.value = name;
    box.defaultChecked = true;
    label.append(box, name);
    return label;
  }));
}

async function showSettlement() {
  try {
    const { transfers } = await send("GET", "/settlement");
    $("#transfers").replaceChildren(
      ...(transfers.length
        ? transfers.map((t) => line(`${t.from} pays ${t.to}`, number(t.amount)))
        : [element("li", "Nobody owes anything", "center")]));
  } catch (error) {
    $("#transfers").replaceChildren(element("li", error.message, "center"));
  }
}

async function change(method, path, data) {
  $("#message").textContent = "";
  try {
    await send(method, path, data);
  } catch (error) {
    $("#message").textContent = error.message;
    return false;
  }
  showTrip(await send("GET", "/trip"));
  showSettlement();
  return true;
}

$("#person-form").onsubmit = async (event) => {
  event.preventDefault();
  const form = event.target;
  if (await change("POST", "/people", { name: form.person.value })) form.reset();
};

$("#expense-form").onsubmit = async (event) => {
  event.preventDefault();
  const form = event.target;
  const added = await change("POST", "/expenses", {
    title: form.what.value,
    amount: Number(form.amount.value),
    paid_by: form.payer.value,
    shared_by: [...document.querySelectorAll("#shared input:checked")].map((box) => box.value),
  });
  if (added) form.reset();
};

$("#refresh").onclick = showSettlement;
$("#clear").onclick = () => change("DELETE", "/trip");

send("GET", "/trip").then(showTrip).then(showSettlement);
