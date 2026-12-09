/**
 * ======================================================================
 *  تمرین ۱ — مولفه‌ی نرم‌افزاری «محاسبه‌گر فاکتور» (SaeInvoice)   نسخه 1.0.0
 *  زبان: JavaScript (ES2015+)  —  هم در مرورگر و هم در Node.js کار می‌کند
 * ======================================================================
 *
 * «مولفه» (Component) چیست؟
 *   بخشی از نرم‌افزار که: ۱) مستقل و قابل‌جایگزینی است، ۲) فقط از طریق «رابط» (Interface) با دنیای بیرون
 *   حرف می‌زند و جزئیات داخلی‌اش پنهان است (Encapsulation)، ۳) وابستگی‌هایش را صریح اعلام می‌کند.
 *
 * ویژگی‌های مولفه‌ی ما (چیزهایی که در ارائه باید نشان بدهی):
 *   ◼ رابط ارائه‌شده (Provided Interface) ..... IInvoice  → متدهای addItem، removeItem، getSummary و ...
 *   ◼ رابط موردنیاز (Required Interface) ...... ITaxPolicy → مولفه خودش مالیات را حساب نمی‌کند؛
 *                                                 یک «سیاست مالیاتی» از بیرون می‌گیرد (Dependency Injection)
 *   ◼ پنهان‌سازی (Encapsulation) ............... وضعیت داخلی در closure است و از بیرون قابل دست‌کاری نیست
 *   ◼ قابل‌جایگزینی (Replaceability) ........... سیاست مالیاتی را می‌شود بدون تغییر مولفه عوض کرد
 *   ◼ رویداد (Event) ........................... هر تغییر، رویداد "change" می‌فرستد (الگوی Observer)
 *   ◼ قابل‌بسته‌بندی .......................... مشخصات در component.json (Manifest) توصیف شده است
 *
 * پول بر حسب «ریال» و به‌صورت عدد صحیح نگه‌داری می‌شود تا خطای اعشار پیش نیاید.
 */
(function (root, factory) {
  // الگوی UMD: اگر در Node بودیم module.exports، اگر در مرورگر بودیم متغیر سراسری SaeInvoice می‌سازد
  if (typeof module === 'object' && module.exports) { module.exports = factory(); }
  else { root.SaeInvoice = factory(); }
}(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const VERSION = '1.0.0';

  /** خطای اختصاصی مولفه؛ کاربر می‌تواند با instanceof آن را از خطاهای دیگر تشخیص دهد */
  class InvoiceError extends Error {
    constructor(message) { super(message); this.name = 'InvoiceError'; }
  }

  /* ====================================================================
   *  بخش ۱) رابط موردنیاز: ITaxPolicy  +  سه پیاده‌سازی آماده
   *  هر شیئی که این دو عضو را داشته باشد یک «سیاست مالیاتی» معتبر است:
   *      name: string            — نام نمایشی
   *      calculate(amount): int  — مالیات مبلغِ مشمول را برمی‌گرداند
   * ==================================================================== */

  /** سیاست نرخ ثابت، مثلاً ۱۰٪ (نرخ نمونه است، قانونی نیست) */
  function flatRatePolicy(ratePercent) {
    if (!(ratePercent >= 0 && ratePercent <= 100)) throw new InvoiceError('نرخ مالیات باید بین ۰ تا ۱۰۰ باشد');
    return { name: 'نرخ ثابت ' + ratePercent + '٪', calculate: amount => Math.round(amount * ratePercent / 100) };
  }

  /** سیاست معاف از مالیات */
  function exemptPolicy() {
    return { name: 'معاف از مالیات', calculate: () => 0 };
  }

  /**
   * سیاست پلکانی: برای هر «پله» نرخ جدا. مثال: تا ۱۰ میلیون ریال ۰٪ و بالاتر از آن ۱۰٪
   * brackets = [{ upTo: 10000000, rate: 0 }, { upTo: Infinity, rate: 10 }]
   */
  function tieredPolicy(brackets) {
    return {
      name: 'مالیات پلکانی',
      calculate: function (amount) {
        let tax = 0, lower = 0;
        for (const b of brackets) {
          if (amount > lower) tax += (Math.min(amount, b.upTo) - lower) * b.rate / 100;
          lower = b.upTo;
        }
        return Math.round(tax);
      },
    };
  }

  /** بررسی می‌کند شیء ورودی واقعاً رابط ITaxPolicy را پیاده کرده باشد (قرارداد را اجرا می‌کند) */
  function assertTaxPolicy(p) {
    if (!p || typeof p.name !== 'string' || typeof p.calculate !== 'function') {
      throw new InvoiceError('سیاست مالیاتی نامعتبر است: باید name و calculate(amount) داشته باشد');
    }
  }

  /* ====================================================================
   *  بخش ۲) خود مولفه: کارخانه‌ی createInvoice
   *  هر بار صدا زدن، یک «نمونه‌ی مستقل» با وضعیت داخلی خودش می‌سازد.
   * ==================================================================== */
  function createInvoice(options) {
    options = options || {};

    // ----- وضعیت داخلی (خصوصی): از بیرون دیده نمی‌شود -----
    let items = [];            // [{id, name, unitPrice, quantity}]
    let nextId = 1;            // شمارنده‌ی شناسه‌ی ردیف‌ها
    let discountPercent = 0;   // درصد تخفیف کل فاکتور
    let taxPolicy = options.taxPolicy || flatRatePolicy(10);   // وابستگی تزریق‌شده (یا پیش‌فرض)
    assertTaxPolicy(taxPolicy);
    const listeners = [];      // شنونده‌های رویداد

    /** اطلاع‌رسانی به همه‌ی شنونده‌ها (Observer) */
    function emit(type, detail) {
      listeners.slice().forEach(fn => { try { fn({ type, detail }); } catch (e) { /* خطای شنونده نباید مولفه را خراب کند */ } });
    }

    /** اعتبارسنجی ورودی‌ها: مولفه هرگز داده‌ی نامعتبر را قبول نمی‌کند */
    function needInt(value, what, min) {
      if (!Number.isInteger(value) || value < min) throw new InvoiceError(what + ' باید عدد صحیح و حداقل ' + min + ' باشد');
    }
    function findItem(id) {
      const it = items.find(x => x.id === id);
      if (!it) throw new InvoiceError('ردیفی با شناسه‌ی ' + id + ' وجود ندارد');
      return it;
    }

    // ----- رابط ارائه‌شده: IInvoice -----
    const api = {
      /** مشخصات مولفه */
      info: { name: 'SaeInvoice', version: VERSION },

      /** افزودن یک ردیف؛ شناسه‌ی ردیف را برمی‌گرداند */
      addItem(name, unitPrice, quantity) {
        quantity = quantity === undefined ? 1 : quantity;
        if (typeof name !== 'string' || !name.trim()) throw new InvoiceError('نام کالا نباید خالی باشد');
        needInt(unitPrice, 'قیمت واحد', 0);
        needInt(quantity, 'تعداد', 1);
        const id = nextId++;
        items.push({ id, name: name.trim(), unitPrice, quantity });
        emit('change', { action: 'addItem', id });
        return id;
      },

      /** حذف یک ردیف */
      removeItem(id) {
        findItem(id);
        items = items.filter(x => x.id !== id);
        emit('change', { action: 'removeItem', id });
      },

      /** تغییر تعداد یک ردیف */
      updateQuantity(id, quantity) {
        needInt(quantity, 'تعداد', 1);
        findItem(id).quantity = quantity;
        emit('change', { action: 'updateQuantity', id });
      },

      /** تنظیم درصد تخفیف (۰ تا ۱۰۰) */
      setDiscountPercent(p) {
        if (typeof p !== 'number' || !(p >= 0 && p <= 100)) throw new InvoiceError('درصد تخفیف باید بین ۰ تا ۱۰۰ باشد');
        discountPercent = p;
        emit('change', { action: 'setDiscountPercent', value: p });
      },

      /** جایگزین‌کردن سیاست مالیاتی در زمان اجرا (Replaceability) */
      setTaxPolicy(policy) {
        assertTaxPolicy(policy);
        taxPolicy = policy;
        emit('change', { action: 'setTaxPolicy', value: policy.name });
      },

      /** محاسبه‌ی خلاصه‌ی فاکتور: همیشه یک «کپی» برمی‌گرداند تا بیرون نتواند وضعیت داخلی را تغییر دهد */
      getSummary() {
        const lines = items.map(it => ({ id: it.id, name: it.name, unitPrice: it.unitPrice,
                                         quantity: it.quantity, lineTotal: it.unitPrice * it.quantity }));
        const subtotal = lines.reduce((s, l) => s + l.lineTotal, 0);
        const discount = Math.round(subtotal * discountPercent / 100);
        const taxable = subtotal - discount;
        const tax = Math.round(taxPolicy.calculate(taxable));
        return { items: lines, subtotal, discountPercent, discount, taxable, tax,
                 total: taxable + tax, taxPolicy: taxPolicy.name };
      },

      /** پاک‌کردن همه‌ی ردیف‌ها و تخفیف */
      clear() { items = []; discountPercent = 0; emit('change', { action: 'clear' }); },

      /** ذخیره‌ی وضعیت (برای نگهداری یا ارسال). سیاست مالیاتی ذخیره نمی‌شود چون وابستگی بیرونی است */
      toJSON() { return { version: VERSION, items: items.map(x => ({ ...x })), nextId, discountPercent }; },

      /** بازیابی وضعیت از خروجی toJSON */
      fromJSON(state) {
        if (!state || !Array.isArray(state.items)) throw new InvoiceError('وضعیت ذخیره‌شده نامعتبر است');
        items = state.items.map(x => ({ id: x.id, name: x.name, unitPrice: x.unitPrice, quantity: x.quantity }));
        nextId = state.nextId || (items.reduce((m, x) => Math.max(m, x.id), 0) + 1);
        discountPercent = state.discountPercent || 0;
        emit('change', { action: 'fromJSON' });
      },

      /** ثبت شنونده؛ تابعی برمی‌گرداند که با صدا زدنش شنونده حذف می‌شود */
      on(event, handler) {
        if (event !== 'change') throw new InvoiceError('فقط رویداد change پشتیبانی می‌شود');
        listeners.push(handler);
        return function off() { const i = listeners.indexOf(handler); if (i >= 0) listeners.splice(i, 1); };
      },
    };

    // شیء را «فریز» می‌کنیم تا کاربر نتواند متدهای مولفه را عوض کند (رابط ثابت)
    return Object.freeze(api);
  }

  /* ----- آنچه مولفه به بیرون صادر می‌کند (رابط عمومی بسته‌ی نرم‌افزاری) ----- */
  return Object.freeze({
    version: VERSION,
    createInvoice,
    policies: Object.freeze({ flatRate: flatRatePolicy, exempt: exemptPolicy, tiered: tieredPolicy }),
    InvoiceError,
  });
}));
