// File: CartCom.cs
// COM component: ShoppingCart (provides ICart, requires IDiscount)
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;

namespace ShoppingCartCom
{
    // ---------- Requires interface (what the cart needs from outside) ----------
    [ComVisible(true)]
    [Guid("2E7B364C-2ABA-4DEB-8213-6E272344DDF2")]
    [InterfaceType(ComInterfaceType.InterfaceIsDual)]
    public interface IDiscount
    {
        double Apply(double total);
    }

    [ComVisible(true)]
    [Guid("A9A926C8-4E08-439B-9778-183099054C40")]
    [InterfaceType(ComInterfaceType.InterfaceIsDual)]
    public interface IPercentDiscount
    {
        double Percent { get; set; }
        double Apply(double total);
    }

    // ---------- Provides interface (what the cart offers to clients) ----------
    [ComVisible(true)]
    [Guid("89173B9B-3D55-43F0-A795-91505EEDE3B6")]
    [InterfaceType(ComInterfaceType.InterfaceIsDual)]
    public interface ICart
    {
        void AddItem(string name, double price, int quantity);
        void RemoveItem(string name);
        double GetTotal();
        int GetItemCount();
        void Clear();
        void SetDiscount(IDiscount discount);
    }

    // ---------- Replaceable discount implementations ----------
    [ComVisible(true)]
    [Guid("2EEB30AD-05C9-4BC1-8566-8D42FAEAD07A")]
    [ProgId("ShoppingCartCom.NoDiscount")]
    [ClassInterface(ClassInterfaceType.None)]
    public class NoDiscount : IDiscount
    {
        public double Apply(double total)
        {
            return total;
        }
    }

    [ComVisible(true)]
    [Guid("3A03650B-3E7F-4E1A-A546-E51BBB5FAE49")]
    [ProgId("ShoppingCartCom.PercentDiscount")]
    [ClassInterface(ClassInterfaceType.None)]
    [ComDefaultInterface(typeof(IPercentDiscount))]
    public class PercentDiscount : IPercentDiscount, IDiscount
    {
        private double _percent;

        public double Percent
        {
            get { return _percent; }
            set { _percent = value; }
        }

        public double Apply(double total)
        {
            return total - (total * _percent / 100.0);
        }
    }

    // ---------- The component itself ----------
    [ComVisible(true)]
    [Guid("EA3A1C5C-00E1-4BA0-B24D-F33595E2E73F")]
    [ProgId("ShoppingCartCom.Cart")]
    [ClassInterface(ClassInterfaceType.None)]
    [ComDefaultInterface(typeof(ICart))]
    public class Cart : ICart
    {
        // Private state (encapsulation)
        private class Line
        {
            public double Price;
            public int Quantity;
        }

        private readonly Dictionary<string, Line> _items = new Dictionary<string, Line>();
        private IDiscount _discount = new NoDiscount();

        // COM requires a public parameterless constructor
        public Cart() { }

        public void SetDiscount(IDiscount discount)
        {
            if (discount == null)
                throw new ArgumentNullException("discount");
            _discount = discount;
        }

        public void AddItem(string name, double price, int quantity)
        {
            if (price < 0 || quantity < 1)
                throw new ArgumentException("Invalid price or quantity");

            Line line;
            if (_items.TryGetValue(name, out line))
                line.Quantity += quantity;
            else
                _items[name] = new Line { Price = price, Quantity = quantity };
        }

        public void RemoveItem(string name)
        {
            _items.Remove(name);
        }

        public double GetTotal()
        {
            double total = 0;
            foreach (Line line in _items.Values)
                total += line.Price * line.Quantity;
            return _discount.Apply(total);
        }

        public int GetItemCount()
        {
            return _items.Count;
        }

        public void Clear()
        {
            _items.Clear();
        }
    }
}
