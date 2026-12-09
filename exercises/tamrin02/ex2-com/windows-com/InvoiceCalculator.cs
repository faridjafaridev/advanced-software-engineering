// =====================================================================
//  تمرین ۲ — مولفه‌ی واقعی COM با C#  (Sae.InvoiceCalculator)
// =====================================================================
//  این کلاس با ویژگی‌های (Attribute) مخصوص، به یک «مولفه‌ی COM» تبدیل می‌شود:
//    [ComVisible(true)]  → کلاس/رابط برای COM قابل مشاهده است
//    [Guid("...")]       → شناسه‌ی یکتا: برای رابط = IID ، برای کلاس = CLSID
//    [ProgId("...")]     → نام خوانا برای CreateObject  (Sae.InvoiceCalculator)
//    [InterfaceType(InterfaceIsDual)] → رابط هم با IDispatch (VBScript) و هم Early-Binding قابل استفاده است
//    [ClassInterface(None)]           → فقط از طریق رابط‌هایی که خودمان تعریف کردیم قابل دسترسی است (قرارداد صریح)
//
//  نکته: IUnknown (QueryInterface / AddRef / Release) را خود CLR به‌صورت خودکار فراهم می‌کند.
//  کلاسی که دو رابط را پیاده کند، یعنی QueryInterface برای هر دو رابط موفق می‌شود.
//
//  ثبت در رجیستری ویندوز:  regasm SaeInvoice.dll /codebase /tlb   (فایل register.bat)
//    HKCR\Sae.InvoiceCalculator\CLSID = {F400FC23-9A47-4105-B1BF-AB23739FD9C2}
//    HKCR\CLSID\{F400FC23-...}\InprocServer32 = mscoree.dll  (CLR، مولفه را بارگذاری می‌کند)
// =====================================================================
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Text;

namespace Sae.Components
{
    // ---------------- رابط اول: عملیات فاکتور (IID = 7544FB4E-...) ----------------
    [ComVisible(true)]
    [Guid("7544FB4E-1CA8-465D-8F50-11CE9CEBDD3A")]
    [InterfaceType(ComInterfaceType.InterfaceIsDual)]
    public interface IInvoiceCalculator
    {
        void SetTaxRate(double percent);                          // نرخ مالیات (۰ تا ۱۰۰)
        void AddItem(string name, double unitPrice, int quantity);// افزودن ردیف
        double GetSubtotal();                                     // جمع قبل از مالیات
        double GetTax();                                          // مالیات
        double GetTotal();                                        // مبلغ نهایی
        void Clear();                                             // پاک‌کردن ردیف‌ها
    }

    // ---------------- رابط دوم: ذخیره/بازیابی وضعیت (IID = 2E4FA5AB-...) ----------------
    [ComVisible(true)]
    [Guid("2E4FA5AB-7643-409A-B396-19ECAA06AFC4")]
    [InterfaceType(ComInterfaceType.InterfaceIsDual)]
    public interface IPersistState
    {
        string Save();                // وضعیت را به یک رشته تبدیل می‌کند
        void Load(string state);      // وضعیت را از رشته بازیابی می‌کند
    }

    // ---------------- کلاس مولفه (CLSID = F400FC23-...) ----------------
    [ComVisible(true)]
    [Guid("F400FC23-9A47-4105-B1BF-AB23739FD9C2")]
    [ProgId("Sae.InvoiceCalculator")]
    [ClassInterface(ClassInterfaceType.None)]
    [ComDefaultInterface(typeof(IInvoiceCalculator))]   // رابط پیش‌فرضی که CreateObject برمی‌گرداند
    public class InvoiceCalculator : IInvoiceCalculator, IPersistState
    {
        // ----- وضعیت داخلی (برای کلاینت COM نامرئی است) -----
        private double taxRate = 10;
        private readonly List<Item> items = new List<Item>();

        private class Item { public string Name; public double UnitPrice; public int Quantity; }

        // سازنده‌ی بدون پارامتر الزامی است (Class Factory با آن شیء می‌سازد)
        public InvoiceCalculator() { }

        public void SetTaxRate(double percent)
        {
            // ArgumentException در COM به HRESULT = E_INVALIDARG (0x80070057) تبدیل می‌شود
            if (percent < 0 || percent > 100) throw new ArgumentException("tax rate must be between 0 and 100");
            taxRate = percent;
        }

        public void AddItem(string name, double unitPrice, int quantity)
        {
            if (string.IsNullOrEmpty(name) || unitPrice < 0 || quantity < 1)
                throw new ArgumentException("invalid item");
            items.Add(new Item { Name = name, UnitPrice = unitPrice, Quantity = quantity });
        }

        public double GetSubtotal()
        {
            double sum = 0;
            foreach (Item it in items) sum += it.UnitPrice * it.Quantity;
            return sum;
        }

        public double GetTax() { return Math.Round(GetSubtotal() * taxRate / 100.0); }

        public double GetTotal() { return GetSubtotal() + GetTax(); }

        public void Clear() { items.Clear(); }

        // ----- IPersistState: قالب ساده‌ی رشته‌ای  rate=10;items=name~price~qty,name~price~qty -----
        public string Save()
        {
            StringBuilder sb = new StringBuilder();
            sb.Append("rate=").Append(taxRate.ToString(CultureInfo.InvariantCulture)).Append(";items=");
            for (int i = 0; i < items.Count; i++)
            {
                if (i > 0) sb.Append(',');
                sb.Append(Uri.EscapeDataString(items[i].Name)).Append('~')
                  .Append(items[i].UnitPrice.ToString(CultureInfo.InvariantCulture)).Append('~')
                  .Append(items[i].Quantity.ToString(CultureInfo.InvariantCulture));
            }
            return sb.ToString();
        }

        public void Load(string state)
        {
            if (string.IsNullOrEmpty(state) || !state.StartsWith("rate=")) throw new ArgumentException("invalid state");
            string[] parts = state.Split(new[] { ";items=" }, StringSplitOptions.None);
            if (parts.Length != 2) throw new ArgumentException("invalid state");

            double rate = double.Parse(parts[0].Substring(5), CultureInfo.InvariantCulture);
            List<Item> loaded = new List<Item>();
            if (parts[1].Length > 0)
            {
                foreach (string raw in parts[1].Split(','))
                {
                    string[] f = raw.Split('~');
                    if (f.Length != 3) throw new ArgumentException("invalid state");
                    loaded.Add(new Item
                    {
                        Name = Uri.UnescapeDataString(f[0]),
                        UnitPrice = double.Parse(f[1], CultureInfo.InvariantCulture),
                        Quantity = int.Parse(f[2], CultureInfo.InvariantCulture)
                    });
                }
            }
            // فقط وقتی همه‌چیز معتبر بود، وضعیت را عوض می‌کنیم (عملیات «همه یا هیچ»)
            taxRate = rate;
            items.Clear();
            items.AddRange(loaded);
        }
    }
}
