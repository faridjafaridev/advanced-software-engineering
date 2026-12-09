/** تست شبیه‌ساز COM در ترمینال:  node simulator/test-node.js */
const C = require('./com-model.js');
let pass = 0, total = 0;
const ok = (t, c, d) => { total++; if (c) pass++; console.log((c ? '✅ ' : '❌ ') + t + (c ? '' : ' → ' + d)); };
const hr = fn => { try { fn(); return null; } catch (e) { return e.hresult; } };

// ۱) کلاس ثبت‌نشده
ok('CoCreateInstance قبل از ثبت: REGDB_E_CLASSNOTREG', hr(() => C.CoCreateInstance(C.CLSID_InvoiceCalculator, C.IID.IInvoiceCalculator)) === C.HRESULT.REGDB_E_CLASSNOTREG);
ok('ProgID ثبت‌نشده: CO_E_CLASSSTRING', hr(() => C.CreateObject('No.Such')) === C.HRESULT.CO_E_CLASSSTRING);

// ۲) ثبت و ساخت
C.registerSampleClass(C.localRegistry);
ok('CLSIDFromProgID', C.localRegistry.clsidFromProgId(C.PROGID) === C.CLSID_InvoiceCalculator);
const p1 = C.CoCreateInstance(C.CLSID_InvoiceCalculator, C.IID.IInvoiceCalculator);
ok('RefCount بعد از CoCreateInstance = 1', p1.__refs() === 1, p1.__refs());
p1.SetTaxRate(10); p1.AddItem('کتاب', 1500000, 2); p1.AddItem('خودکار', 50000, 4);
ok('GetSubtotal', p1.GetSubtotal() === 3200000);
ok('GetTotal', p1.GetTotal() === 3520000);
ok('رابط فقط متدهای خودش را دارد', typeof p1.Save === 'undefined');

// ۳) QueryInterface
const p2 = p1.QueryInterface(C.IID.IPersistState);
ok('QueryInterface رابط دوم؛ RefCount = 2', p2.__refs() === 2, p2.__refs());
ok('رابط دوم متدهای خودش را دارد', typeof p2.Save === 'function' && typeof p2.AddItem === 'undefined');
ok('رابط ناموجود: E_NOINTERFACE', hr(() => p1.QueryInterface(C.IID.IUnsupported)) === C.HRESULT.E_NOINTERFACE);
ok('QueryInterface ناموفق RefCount را عوض نمی‌کند', p1.__refs() === 2);
const state = p2.Save();

// ۴) رابط خطای ورودی
ok('ورودی نامعتبر: E_INVALIDARG', hr(() => p1.SetTaxRate(500)) === C.HRESULT.E_INVALIDARG);

// ۵) Release و نابودی
p1.Release(); ok('بعد از یک Release شیء زنده است', C.liveObjectCount() === 1);
p2.Release(); ok('RefCount صفر: شیء نابود شد', C.liveObjectCount() === 0);
ok('استفاده بعد از نابودی: RPC_E_DISCONNECTED', hr(() => p1.GetTotal()) === C.HRESULT.RPC_E_DISCONNECTED);

// ۶) Save / Load روی شیء جدید
const q = C.CreateObject(C.PROGID); const qp = q.QueryInterface(C.IID.IPersistState); qp.Load(state);
ok('Load وضعیت ذخیره‌شده', q.GetTotal() === 3520000);
qp.Release(); q.Release();

// ۷) DCOM
ok('سرور ناموجود: RPC_S_SERVER_UNAVAILABLE', hr(() => C.CoCreateInstanceEx(C.CLSID_InvoiceCalculator, C.IID.IInvoiceCalculator, 'NOPE')) === C.HRESULT.RPC_S_SERVER_UNAVAILABLE);
const srv = C.createMachine('SERVER01');
ok('کلاس روی سرور ثبت نیست: REGDB_E_CLASSNOTREG', hr(() => C.CoCreateInstanceEx(C.CLSID_InvoiceCalculator, C.IID.IInvoiceCalculator, 'SERVER01')) === C.HRESULT.REGDB_E_CLASSNOTREG);
C.registerSampleClass(srv.registry);
const r1 = C.CoCreateInstanceEx(C.CLSID_InvoiceCalculator, C.IID.IInvoiceCalculator, 'SERVER01');
r1.AddItem('راه دور', 1000, 3);
ok('فراخوانی راه دور (Proxy→Stub)', r1.GetTotal() === 3300, r1.GetTotal());
const r2 = r1.QueryInterface(C.IID.IPersistState);
ok('QueryInterface راه دور؛ RefCount سرور = 2', r2.__refs() === 2, r2.__refs());
ok('خطای راه دور به کلاینت منتقل می‌شود', hr(() => r1.SetTaxRate(999)) === C.HRESULT.E_INVALIDARG);
ok('Proxy مشخص می‌کند روی کدام ماشین است', r1.__remote === 'SERVER01');
r1.Release(); r2.Release();
ok('پایان: همه‌ی اشیا نابود شدند', C.liveObjectCount() === 0, C.liveObjectCount());

console.log('\n' + pass + ' / ' + total + ' تست قبول شد');
process.exit(pass === total ? 0 : 1);
