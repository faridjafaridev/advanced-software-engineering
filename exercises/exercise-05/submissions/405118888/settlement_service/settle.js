// Amounts are whole tomans. When a split leaves a remainder,
// the first people in the list pay one toman more.
function balances(people, expenses) {
  const result = new Map(people.map((person) => [person, 0]));
  for (const { paid_by, amount, shared_by } of expenses) {
    result.set(paid_by, result.get(paid_by) + amount);
    const share = Math.floor(amount / shared_by.length);
    const remainder = amount % shared_by.length;
    shared_by.forEach((person, i) => {
      result.set(person, result.get(person) - share - (i < remainder ? 1 : 0));
    });
  }
  return result;
}

// Match the biggest debt with the biggest credit until nobody owes anything.
function transfers(balanceMap) {
  const open = [...balanceMap].map(([person, amount]) => ({ person, amount }));
  const result = [];
  while (true) {
    open.sort((a, b) => a.amount - b.amount);
    const debtor = open[0];
    const creditor = open[open.length - 1];
    if (!debtor || debtor.amount === 0) return result;
    const amount = Math.min(-debtor.amount, creditor.amount);
    debtor.amount += amount;
    creditor.amount -= amount;
    result.push({ from: debtor.person, to: creditor.person, amount });
  }
}

function check({ people, expenses }) {
  if (!Array.isArray(people) || !Array.isArray(expenses)) {
    return "people and expenses must be lists";
  }
  for (const { paid_by, amount, shared_by } of expenses) {
    if (!Number.isSafeInteger(amount) || amount <= 0) return "amount must be a positive whole number";
    if (!Array.isArray(shared_by) || shared_by.length === 0) return "shared_by cannot be empty";
    const stranger = [paid_by, ...shared_by].find((person) => !people.includes(person));
    if (stranger !== undefined) return `${stranger} is not on this trip`;
  }
  return null;
}

module.exports = { balances, transfers, check };
