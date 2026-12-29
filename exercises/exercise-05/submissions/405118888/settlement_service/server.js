const http = require("node:http");
const { balances, transfers, check } = require("./settle");

const PORT = 8502;

function reply(response, status, data) {
  response.writeHead(status, { "Content-Type": "application/json" });
  response.end(JSON.stringify(data));
}

async function readJson(request) {
  let body = "";
  request.setEncoding("utf8");
  for await (const chunk of request) body += chunk;
  return JSON.parse(body);
}

const server = http.createServer(async (request, response) => {
  if (request.method === "GET" && request.url === "/health") {
    return reply(response, 200, { status: "ok" });
  }
  if (request.method !== "POST" || request.url !== "/settle") {
    return reply(response, 404, { error: "not found" });
  }

  let problem;
  let trip;
  try {
    trip = await readJson(request);
    problem = check(trip);
  } catch {
    problem = "the request is not valid";
  }
  if (problem) return reply(response, 400, { error: problem });

  const result = balances(trip.people, trip.expenses);
  console.log(`settled ${trip.expenses.length} expenses for ${trip.people.length} people`);
  reply(response, 200, {
    balances: Object.fromEntries(result),
    transfers: transfers(result),
  });
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`Settlement service is running on http://127.0.0.1:${PORT}`);
});
