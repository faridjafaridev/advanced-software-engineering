const test = require("node:test");
const assert = require("node:assert");
const { balances, transfers, check } = require("./settle");

const people = ["Sara", "Reza", "Mina"];

test("one person paid for everyone", () => {
  const result = balances(people, [{ paid_by: "Sara", amount: 300, shared_by: people }]);
  assert.deepEqual(Object.fromEntries(result), { Sara: 200, Reza: -100, Mina: -100 });
  assert.deepEqual(transfers(result), [
    { from: "Reza", to: "Sara", amount: 100 },
    { from: "Mina", to: "Sara", amount: 100 },
  ]);
});

test("no toman gets lost when the amount does not divide", () => {
  const result = balances(people, [{ paid_by: "Mina", amount: 100, shared_by: people }]);
  assert.equal([...result.values()].reduce((a, b) => a + b), 0);
  assert.equal(transfers(result).reduce((sum, t) => sum + t.amount, 0), result.get("Mina"));
});

test("nothing to pay when everyone is even", () => {
  const expenses = people.map((person) => ({ paid_by: person, amount: 90, shared_by: people }));
  assert.deepEqual(transfers(balances(people, expenses)), []);
});

test("someone who is not on the trip is refused", () => {
  const expenses = [{ paid_by: "Ali", amount: 90, shared_by: people }];
  assert.equal(check({ people, expenses }), "Ali is not on this trip");
});
