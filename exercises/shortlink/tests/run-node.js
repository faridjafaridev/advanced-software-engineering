/**
 * اجرای تست‌های قرارداد در ترمینال:   node tests/run-node.js https://دامنه   (یا http://localhost:8090)
 * نیازمند Node.js 18 به بالا (fetch داخلی). کد خروج ۰ = همه موفق.
 */
const { runContractTests } = require('./contract.js');
const sdk = require('../assets/linkshort-sdk.js');

const site = (process.argv[2] || '').replace(/\/+$/, '');
if (!site) { console.error('نشانی سایت را بدهید. مثال: node tests/run-node.js https://link.example.ir'); process.exit(2); }

runContractTests(site + '/api/v1', sdk, (r) => console.log((r.pass ? '✔ ' : '✘ ') + r.id + '  ' + r.title + (r.pass ? '' : '\n      → ' + r.error)))
  .then((all) => {
    const ok = all.filter((r) => r.pass).length;
    console.log('\n' + ok + ' از ' + all.length + ' تست قبول شد');
    process.exit(ok === all.length ? 0 : 1);
  });
