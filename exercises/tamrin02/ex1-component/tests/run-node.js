/**
 * اجرای تست‌ها در ترمینال:   node tests/run-node.js
 * اگر هر تستی رد شود، کد خروج ۱ است (مناسب CI).
 */
const lib = require('../src/invoice-component.js');
const runTests = require('./tests.js');
const results = runTests(lib);
results.forEach(r => console.log((r.pass ? '✅ ' : '❌ ') + r.title + (r.pass ? '' : '  → ' + r.detail)));
const passed = results.filter(r => r.pass).length;
console.log('\n' + passed + ' / ' + results.length + ' تست قبول شد');
process.exit(passed === results.length ? 0 : 1);
