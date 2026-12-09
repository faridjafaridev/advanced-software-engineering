/**
 * ======================================================================
 *  تمرین ۲ — شبیه‌ساز مدل استاندارد COM / DCOM (به زبان JavaScript)
 * ======================================================================
 * COM (Component Object Model) استاندارد مایکروسافت برای ساخت مولفه‌هاست. چون COM واقعی فقط روی ویندوز اجرا می‌شود
 * و هاست لینوکسی cPanel آن را ندارد، این فایل «خودِ قواعد COM» را پیاده می‌کند تا روی هر مرورگری قابل نمایش باشد.
 * (نسخه‌ی واقعی COM با C# در پوشه‌ی windows-com همین تمرین است.)
 *
 * مفاهیم COM و محل آن‌ها در این فایل:
 *   IUnknown ................ ComObject / pointer → QueryInterface ، AddRef ، Release (پایه‌ی همه‌ی رابط‌ها)
 *   شمارش مراجع (Ref Count) .. _refs : وقتی به صفر برسد شیء نابود می‌شود (_finalRelease)
 *   رابط (Interface) ......... هر رابط یک GUID (IID) و فهرست متد دارد؛ فقط از همین راه با شیء کار می‌کنیم
 *   CLSID / ProgID ........... شناسه‌ی یکتای «کلاس» (GUID) و نام خوانا ("Sae.InvoiceCalculator")
 *   Class Factory ............ ClassFactory.CreateInstance — سازنده‌ی شیء
 *   رجیستری .................. Registry — مثل HKEY_CLASSES_ROOT ویندوز (regsvr32 / regasm در آن ثبت می‌کنند)
 *   CoCreateInstance ......... ساخت شیء با CLSID و گرفتن اشاره‌گر رابط
 *   HRESULT .................. کد خطا (مثل 0x80004002 = E_NOINTERFACE)
 *   DCOM ..................... Machine / Stub / Proxy — فراخوانی شیء روی «ماشین دیگر» با Marshaling (JSON به‌جای NDR)
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) { module.exports = factory(); }
  else { root.ComModel = factory(); }
}(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  /* ---------- کدهای HRESULT (مقادیر واقعی ویندوز) ---------- */
  const HRESULT = {
    S_OK: 0x00000000,
    E_NOINTERFACE: 0x80004002,          // شیء این رابط را پشتیبانی نمی‌کند
    E_FAIL: 0x80004005,
    E_INVALIDARG: 0x80070057,           // ورودی نامعتبر
    REGDB_E_CLASSNOTREG: 0x80040154,    // کلاس در رجیستری ثبت نشده
    CO_E_CLASSSTRING: 0x800401F3,       // ProgID نامعتبر
    RPC_E_DISCONNECTED: 0x80010108,     // شیء قطع شده / نابود شده
    RPC_S_SERVER_UNAVAILABLE: 0x800706BA, // سرور راه دور در دسترس نیست (DCOM)
  };
  const hex = n => '0x' + (n >>> 0).toString(16).toUpperCase().padStart(8, '0');

  /** خطای COM: همیشه یک HRESULT دارد */
  class ComError extends Error {
    constructor(hresult, message) {
      super(hex(hresult) + ' — ' + message);
      this.name = 'ComError'; this.hresult = hresult; this.rawMessage = message;
    }
  }

  /* ---------- شناسه‌ها (GUID) ---------- */
  const IID = {
    IUnknown: '{00000000-0000-0000-C000-000000000046}',         // مقدار واقعی استاندارد COM
    IClassFactory: '{00000001-0000-0000-C000-000000000046}',    // مقدار واقعی استاندارد COM
    IInvoiceCalculator: '{7544FB4E-1CA8-465D-8F50-11CE9CEBDD3A}',
    IPersistState: '{2E4FA5AB-7643-409A-B396-19ECAA06AFC4}',
    IUnsupported: '{12345678-0000-0000-0000-000000000000}',     // رابطی که هیچ شیئی ندارد (برای نمایش E_NOINTERFACE)
  };
  const CLSID_InvoiceCalculator = '{F400FC23-9A47-4105-B1BF-AB23739FD9C2}';
  const PROGID = 'Sae.InvoiceCalculator';

  /* ---------- لاگ (برای نمایش در کنسول صفحه) ---------- */
  let logger = function () {};
  function setLogger(fn) { logger = fn || function () {}; }
  const log = (kind, text) => logger(kind, text);   // kind: in | ok | err | dim | rpc

  let objectCounter = 0;
  const liveObjects = new Set();

  /* ====================================================================
   *  ComObject — پایه‌ی هر شیء COM: شمارش مراجع + QueryInterface
   * ==================================================================== */
  class ComObject {
    /** interfaces: { [IID]: { name, methods: ['متد۱', ...] } } — رابط‌هایی که شیء پشتیبانی می‌کند */
    constructor(name, interfaces) {
      this._name = name; this._interfaces = interfaces;
      this._refs = 0; this._alive = true; this._id = ++objectCounter;
      liveObjects.add(this);
      log('dim', 'شیء #' + this._id + ' (' + name + ') ساخته شد، RefCount = 0');
    }

    _addRef() { this._refs++; log('dim', '   AddRef → RefCount = ' + this._refs); return this._refs; }

    _release() {
      this._refs--;
      log('dim', '   Release → RefCount = ' + this._refs);
      if (this._refs === 0) this._finalRelease();   // وقتی کسی شیء را نمی‌خواهد، نابود می‌شود
      return this._refs;
    }

    _finalRelease() {
      this._alive = false; liveObjects.delete(this);
      log('err', '💥 شیء #' + this._id + ' نابود شد (RefCount = 0، حافظه آزاد شد)');
    }

    _assertAlive() {
      if (!this._alive) throw new ComError(HRESULT.RPC_E_DISCONNECTED, 'The object invoked has disconnected from its clients');
    }

    /** QueryInterface: «آیا این رابط را داری؟» اگر بله، یک اشاره‌گر (با AddRef) می‌دهد؛ وگرنه E_NOINTERFACE */
    _queryInterface(iid) {
      this._assertAlive();
      if (iid === IID.IUnknown || this._interfaces[iid]) { this._addRef(); return this._makePointer(iid); }
      throw new ComError(HRESULT.E_NOINTERFACE, 'No such interface supported');
    }

    /** ساخت «اشاره‌گر رابط»: شیئی که فقط متدهای همان رابط (و IUnknown) را نشان می‌دهد */
    _makePointer(iid) {
      const self = this;
      const def = iid === IID.IUnknown ? { name: 'IUnknown', methods: [] } : this._interfaces[iid];
      const ptr = {
        __iid: iid, __name: def.name, __methods: def.methods.slice(),
        __refs: () => self._refs,                                   // فقط برای نمایش در صفحه
        QueryInterface(otherIid) { log('in', def.name + '::QueryInterface(' + otherIid + ')'); return self._queryInterface(otherIid); },
        AddRef() { self._assertAlive(); log('in', def.name + '::AddRef()'); return self._addRef(); },
        Release() { self._assertAlive(); log('in', def.name + '::Release()'); return self._release(); },
      };
      def.methods.forEach(function (m) {
        ptr[m] = function () {
          self._assertAlive();
          const args = Array.prototype.slice.call(arguments);
          log('in', def.name + '::' + m + '(' + args.map(a => JSON.stringify(a)).join(', ') + ')');
          const r = self[m].apply(self, args);
          log('ok', '   ← ' + (r === undefined ? 'S_OK' : JSON.stringify(r)));
          return r;
        };
      });
      return ptr;
    }
  }

  /* ====================================================================
   *  کلاس نمونه: Sae.InvoiceCalculator (دو رابط: IInvoiceCalculator و IPersistState)
   * ==================================================================== */
  class InvoiceCalculatorObject extends ComObject {
    constructor() {
      const ifaces = {};
      ifaces[IID.IInvoiceCalculator] = { name: 'IInvoiceCalculator', methods: ['SetTaxRate', 'AddItem', 'GetSubtotal', 'GetTax', 'GetTotal', 'Clear'] };
      ifaces[IID.IPersistState] = { name: 'IPersistState', methods: ['Save', 'Load'] };
      super(PROGID, ifaces);
      this._items = []; this._rate = 10;
    }
    SetTaxRate(percent) {
      if (!(percent >= 0 && percent <= 100)) throw new ComError(HRESULT.E_INVALIDARG, 'tax rate must be between 0 and 100');
      this._rate = percent;
    }
    AddItem(name, unitPrice, quantity) {
      if (!name || unitPrice < 0 || !(quantity >= 1)) throw new ComError(HRESULT.E_INVALIDARG, 'invalid item');
      this._items.push({ name: String(name), unitPrice: Number(unitPrice), quantity: Number(quantity) });
    }
    GetSubtotal() { return this._items.reduce((s, i) => s + i.unitPrice * i.quantity, 0); }
    GetTax() { return Math.round(this.GetSubtotal() * this._rate / 100); }
    GetTotal() { return this.GetSubtotal() + this.GetTax(); }
    Clear() { this._items = []; }
    Save() { return JSON.stringify({ rate: this._rate, items: this._items }); }
    Load(json) {
      let s; try { s = JSON.parse(json); } catch (e) { throw new ComError(HRESULT.E_INVALIDARG, 'state is not valid JSON'); }
      if (!s || !Array.isArray(s.items)) throw new ComError(HRESULT.E_INVALIDARG, 'invalid state');
      this._rate = s.rate; this._items = s.items;
    }
  }

  /* ====================================================================
   *  ClassFactory — سازنده‌ی شیء (IClassFactory::CreateInstance)
   * ==================================================================== */
  class ClassFactory {
    constructor(createFn) { this._createFn = createFn; }
    CreateInstance(iid) {
      const obj = this._createFn();              // شیء با RefCount = 0 ساخته می‌شود
      try { return obj._queryInterface(iid); }   // QueryInterface اولین مرجع را می‌دهد (RefCount = 1)
      catch (e) { obj._finalRelease(); throw e; }// اگر رابط درخواستی را نداشت، شیء بلافاصله نابود می‌شود
    }
  }

  /* ====================================================================
   *  Registry — معادل HKEY_CLASSES_ROOT ویندوز
   * ==================================================================== */
  class Registry {
    constructor(machineName) { this.machineName = machineName || 'LOCALHOST'; this._byClsid = {}; this._byProgId = {}; }

    /** ثبت کلاس (کاری که regsvr32 یا regasm انجام می‌دهند) */
    register(entry) {
      this._byClsid[entry.clsid] = entry; this._byProgId[entry.progId] = entry.clsid;
      log('dim', '[' + this.machineName + '] HKCR\\CLSID\\' + entry.clsid + '\\InprocServer32 = ' + entry.server);
      log('dim', '[' + this.machineName + '] HKCR\\' + entry.progId + '\\CLSID = ' + entry.clsid);
    }
    unregister(clsid) {
      const e = this._byClsid[clsid];
      if (e) { delete this._byProgId[e.progId]; delete this._byClsid[clsid]; log('dim', '[' + this.machineName + '] ثبت کلاس حذف شد: ' + e.progId); }
    }
    clsidFromProgId(progId) {
      const c = this._byProgId[progId];
      if (!c) throw new ComError(HRESULT.CO_E_CLASSSTRING, 'Invalid class string: ' + progId);
      return c;
    }
    getEntry(clsid) {
      const e = this._byClsid[clsid];
      if (!e) throw new ComError(HRESULT.REGDB_E_CLASSNOTREG, 'Class not registered: ' + clsid);
      return e;
    }
    entries() { return Object.keys(this._byClsid).map(k => this._byClsid[k]); }
  }

  /** رجیستری ماشین محلی */
  const localRegistry = new Registry('LOCALHOST');

  /** ثبت کلاس نمونه در یک رجیستری (معادل regasm SaeInvoice.dll) */
  function registerSampleClass(registry) {
    registry.register({
      clsid: CLSID_InvoiceCalculator, progId: PROGID, description: 'Sae Invoice Calculator',
      server: 'SaeInvoice.dll (InprocServer32, ThreadingModel=Both)',
      factory: new ClassFactory(() => new InvoiceCalculatorObject()),
    });
  }

  /* ====================================================================
   *  توابع سراسری COM
   * ==================================================================== */

  /** CoCreateInstance: ساخت شیء با CLSID و گرفتن اشاره‌گر رابط */
  function CoCreateInstance(clsid, iid, registry) {
    registry = registry || localRegistry;
    log('in', 'CoCreateInstance(' + clsid + ', ' + iid + ')');
    return registry.getEntry(clsid).factory.CreateInstance(iid);
  }

  /** CreateObject("ProgID"): مثل VBScript — ProgID را به CLSID تبدیل و شیء را با رابط پیش‌فرض می‌سازد */
  function CreateObject(progId) {
    log('in', 'CreateObject("' + progId + '")');
    const clsid = localRegistry.clsidFromProgId(progId);
    return localRegistry.getEntry(clsid).factory.CreateInstance(IID.IInvoiceCalculator);
  }

  /* ====================================================================
   *  DCOM — فراخوانی شیء روی «ماشین دیگر»
   *   Proxy (سمت کلاینت) ← پیام ORPC (اینجا JSON) → Stub (سمت سرور) ← شیء واقعی
   *   Marshaling = تبدیل پارامترها به بسته‌ی قابل ارسال در شبکه
   * ==================================================================== */
  const machines = {};

  class Machine {
    constructor(name, latencyMs) {
      this.name = name; this.latencyMs = latencyMs === undefined ? 30 : latencyMs;
      this.registry = new Registry(name);   // رجیستری مخصوص همان ماشین (کلاس باید روی سرور ثبت شده باشد)
      this._handles = new Map(); this._n = 0;
    }
    _export(ptr) { const h = ++this._n; this._handles.set(h, ptr); return h; }   // شیء روی سرور می‌ماند؛ فقط «دستگیره» می‌رود

    /** Stub: درخواست را از حالت بسته خارج (Unmarshal)، روی شیء واقعی اجرا و پاسخ را دوباره بسته‌بندی می‌کند */
    _invoke(requestJson) {
      const req = JSON.parse(requestJson);
      const ptr = this._handles.get(req.h);
      try {
        let result;
        if (req.method === 'QueryInterface') {
          const p2 = ptr.QueryInterface(req.args[0]);
          result = { handle: this._export(p2), iid: p2.__iid, name: p2.__name, methods: p2.__methods };
        } else {
          result = ptr[req.method].apply(null, req.args || []);
        }
        return JSON.stringify({ ok: true, result: result === undefined ? null : result });
      } catch (e) {
        return JSON.stringify({ ok: false, hresult: e.hresult || HRESULT.E_FAIL, message: e.rawMessage || e.message });
      }
    }

    /** مسیر شبکه‌ی شبیه‌سازی‌شده: لاگ + تأخیر فرضی */
    call(req) {
      const json = JSON.stringify(req);
      log('rpc', '📡 ORPC → ' + this.name + ' (' + json.length + ' بایت، تأخیر ~' + this.latencyMs + 'ms): ' + json);
      const resp = this._invoke(json);
      log('rpc', '📡 ORPC ← ' + this.name + ': ' + resp);
      return JSON.parse(resp);
    }
  }

  function createMachine(name, latencyMs) { machines[name] = new Machine(name, latencyMs); return machines[name]; }

  /** Proxy: به کلاینت همان رابط را نشان می‌دهد ولی هر متد را به سرور می‌فرستد (شفافیت مکانی) */
  function makeProxy(machine, info) {
    const proxy = { __iid: info.iid, __name: info.name, __methods: info.methods.slice(), __remote: machine.name,
                    __refs: () => { const p = machine._handles.get(info.handle); return p ? p.__refs() : 0; } };
    function remote(method, args) {
      const r = machine.call({ h: info.handle, method: method, args: args });
      if (!r.ok) throw new ComError(r.hresult, r.message);
      return r.result;
    }
    proxy.AddRef = () => remote('AddRef', []);
    proxy.Release = () => remote('Release', []);
    proxy.QueryInterface = iid => makeProxy(machine, remote('QueryInterface', [iid]));
    info.methods.forEach(m => { proxy[m] = function () { return remote(m, Array.prototype.slice.call(arguments)); }; });
    return proxy;
  }

  /** CoCreateInstanceEx با نام سرور: شیء روی ماشین دیگر ساخته می‌شود و Proxy برمی‌گردد */
  function CoCreateInstanceEx(clsid, iid, serverName) {
    log('in', 'CoCreateInstanceEx(' + clsid + ', ' + iid + ', server="' + serverName + '")');
    const machine = machines[serverName];
    if (!machine) throw new ComError(HRESULT.RPC_S_SERVER_UNAVAILABLE, 'The RPC server is unavailable: ' + serverName);
    const ptr = machine.registry.getEntry(clsid).factory.CreateInstance(iid);   // ساخت روی سرور
    return makeProxy(machine, { handle: machine._export(ptr), iid: ptr.__iid, name: ptr.__name, methods: ptr.__methods });
  }

  return {
    HRESULT, hex, ComError, IID, CLSID_InvoiceCalculator, PROGID, setLogger,
    ComObject, ClassFactory, Registry, localRegistry, registerSampleClass,
    CoCreateInstance, CreateObject, Machine, machines, createMachine, CoCreateInstanceEx,
    liveObjectCount: () => liveObjects.size,
  };
}));
