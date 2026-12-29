using System.Windows;
using WpfThreeServices.Data.Entities;
using WpfThreeServices.Services;

namespace WpfThreeServices;

public partial class MainWindow : Window
{
    private readonly InventoryService _inventoryService;
    private readonly PricingService _pricingService;
    private readonly OrderService _orderService;

    public MainWindow()
    {
        InitializeComponent();

        // نمونه‌سازی و تزریق وابستگی دستی بین سرویس‌ها
        _inventoryService = new InventoryService();
        _pricingService = new PricingService();
        _orderService = new OrderService(_inventoryService, _pricingService);

        LoadProducts();
    }

    private void LoadProducts(int? selectedId = null)
    {
        ProductComboBox.ItemsSource = null;
        ProductComboBox.ItemsSource = _inventoryService.GetAllProducts();

        if (selectedId.HasValue)
        {
            foreach (Product item in ProductComboBox.Items)
            {
                if (item.Id == selectedId.Value)
                {
                    ProductComboBox.SelectedItem = item;
                    break;
                }
            }
        }
        else if (ProductComboBox.Items.Count > 0)
        {
            ProductComboBox.SelectedIndex = 0;
        }
    }

    private void OrderButton_Click(object sender, RoutedEventArgs e)
    {
        if (ProductComboBox.SelectedItem is not Product selectedProduct)
        {
            MessageBox.Show("لطفاً یک کالا انتخاب کنید.");
            return;
        }

        if (!int.TryParse(QuantityTextBox.Text, out int quantity))
        {
            MessageBox.Show("لطفاً یک عدد صحیح برای تعداد وارد کنید.");
            return;
        }

        // فراخوانی سرویس هماهنگ‌کننده
        var result = _orderService.PlaceOrder(selectedProduct.Id, quantity);

        // ثبت نتیجه در لیست لاگ
        string time = DateTime.Now.ToString("HH:mm:ss");
        LogListBox.Items.Insert(0, $"[{time}] {result.Message}");

        if (result.IsSuccess)
        {
            // به‌روزرسانی نمایش موجودی در ComboBox
            LoadProducts(selectedProduct.Id);
        }
        else
        {
            MessageBox.Show(result.Message, "خطا", MessageBoxButton.OK, MessageBoxImage.Warning);
        }
    }
}