// File: CartServiced.cs
// COM+ version of the same component: hosted and managed by Component Services
using System;
using System.EnterpriseServices;
using System.Runtime.InteropServices;

namespace ShoppingCartCom
{
    [ComVisible(true)]
    [Guid("8250CECD-0D27-4702-A472-A23025CBFE26")]
    [ProgId("ShoppingCartCom.ServicedCart")]
    [ClassInterface(ClassInterfaceType.None)]
    [Transaction(TransactionOption.Supported)]              // joins a transaction if the caller has one
    [ObjectPooling(Enabled = true, MinPoolSize = 2, MaxPoolSize = 10)]  // reuse ready-made objects
    public class ServicedCart : ServicedComponent, ICart
    {
        private readonly Cart _inner = new Cart();

        public void AddItem(string name, double price, int quantity) { _inner.AddItem(name, price, quantity); }
        public void RemoveItem(string name) { _inner.RemoveItem(name); }
        public double GetTotal() { return _inner.GetTotal(); }
        public int GetItemCount() { return _inner.GetItemCount(); }
        public void Clear() { _inner.Clear(); }
        public void SetDiscount(IDiscount discount) { _inner.SetDiscount(discount); }

        // Called by COM+ when the object returns to the pool: wipe state
        protected override void Deactivate()
        {
            _inner.Clear();
            _inner.SetDiscount(new NoDiscount());
        }

        // Tell COM+ this object may be put back into the pool
        protected override bool CanBePooled()
        {
            return true;
        }
    }
}
