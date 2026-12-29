const list = document.querySelector("#trips");
const message = document.querySelector("#message");
const template = document.querySelector("#pass");
const narrow = matchMedia("(max-width: 760px)");
let airports = {};

async function send(method, path, data) {
  message.textContent = "";
  try {
    const response = await fetch(path, {
      method,
      headers: { "Content-Type": "application/json" },
      body: data && JSON.stringify(data),
    });
    if (!response.ok) throw new Error(`The service refused this (${response.status})`);
    return response.status === 204 ? null : await response.json();
  } catch (error) {
    message.textContent = error.message;
  }
}

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function airportCode(city) {
  const name = city.trim().toLowerCase();
  const known = Object.keys(airports).find((key) => key.toLowerCase() === name);
  return known ? airports[known] : name.slice(0, 3).toUpperCase();
}

const nights = (count) => `${count} ${count === 1 ? "night" : "nights"}`;

function routeStop(stop) {
  const li = element("li");
  const city = element("span", stop.city, "city");
  city.dir = "auto";
  li.append(element("strong", airportCode(stop.city)), city, element("span", nights(stop.nights), "nights"));
  return li;
}

// The ticket has a horizontal and a vertical version, with different class names.
function setDirection(pass) {
  const [direction, line, notches] = narrow.matches
    ? ["vertical", "horizontal", ["left", "right"]]
    : ["horizontal", "vertical", ["top", "bottom"]];
  pass.classList.toggle("bpk-ticket--vertical", narrow.matches);
  pass.querySelector(".main").classList.add(`bpk-ticket__main--${direction}`);
  pass.querySelector(".stub").classList.add(`bpk-ticket__stub--${direction}`);
  pass.querySelector(".punchline").classList.add(`bpk-ticket__punchline--${line}-with-notches`);
  pass.querySelectorAll(".bpk-ticket__notch").forEach((notch, i) => {
    notch.classList.add(`bpk-ticket__notch--${notches[i]}`);
  });
}

function boardingPass(trip) {
  const pass = template.content.cloneNode(true).firstElementChild;
  const find = (selector) => pass.querySelector(selector);
  setDirection(pass);

  find("h2").textContent = trip.name;
  find(".route").append(
    ...(trip.stops.length ? trip.stops.map(routeStop) : [element("li", "Add the first city", "empty")]));
  find(".number").textContent = String(trip.id).padStart(3, "0");
  find(".city-count").textContent = trip.stops.length;
  find(".night-count").textContent = trip.total_nights;

  find(".delete").onclick = async () => {
    await send("DELETE", `/trips/${trip.id}`);
    refresh();
  };
  find(".new-stop").onsubmit = async (event) => {
    event.preventDefault();
    const form = event.target;
    await send("POST", `/trips/${trip.id}/stops`, {
      city: form.city.value,
      nights: Number(form.nights.value),
    });
    refresh();
  };
  return pass;
}

async function refresh() {
  const trips = await send("GET", "/trips");
  if (trips) list.replaceChildren(...trips.map(boardingPass));
}

document.querySelector("#new-trip").onsubmit = async (event) => {
  event.preventDefault();
  const form = event.target;
  await send("POST", "/trips", { name: form.trip.value });
  form.reset();
  refresh();
};

async function start() {
  airports = await send("GET", "/static/airports.json") ?? {};
  document.querySelector("#cities").append(...Object.keys(airports).map((city) => new Option(city)));
  narrow.onchange = refresh;
  refresh();
}

start();
