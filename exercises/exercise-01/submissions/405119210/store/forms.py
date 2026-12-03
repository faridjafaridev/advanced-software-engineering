from django import forms

from .models import Order, Shoe


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer_name', 'phone', 'address']
        labels = {
            'customer_name': 'نام و نام خانوادگی',
            'phone': 'شماره تماس',
            'address': 'آدرس',
        }
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
        }


class ShoeForm(forms.ModelForm):
    class Meta:
        model = Shoe
        fields = [
            'category',
            'name',
            'brand',
            'price',
            'available_sizes',
            'stock',
            'description',
        ]
        labels = {
            'category': 'دسته‌بندی',
            'name': 'نام کفش',
            'brand': 'برند',
            'price': 'قیمت (تومان)',
            'available_sizes': 'سایزهای موجود (با کاما جدا کنید)',
            'stock': 'تعداد موجودی',
            'description': 'توضیحات',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_available_sizes(self):
        raw = self.cleaned_data.get('available_sizes', '')
        sizes = [s.strip() for s in raw.split(',') if s.strip()]
        if not sizes:
            raise forms.ValidationError('حداقل یک سایز معتبر وارد کنید.')
        return ','.join(sizes)
