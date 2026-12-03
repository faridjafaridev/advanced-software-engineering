from django.core.management.base import BaseCommand

from store.models import Category, Shoe


class Command(BaseCommand):
    help = 'افزودن چند مدل کفش نمونه به دیتابیس'

    def handle(self, *args, **options):
        sport, _ = Category.objects.get_or_create(name='ورزشی')
        casual, _ = Category.objects.get_or_create(name='روزمره')
        formal, _ = Category.objects.get_or_create(name='رسمی')

        sample_shoes = [
            {
                'category': sport,
                'name': 'نایک ایر زوم',
                'brand': 'Nike',
                'price': 3500000,
                'available_sizes': '40,41,42,43,44',
                'stock': 10,
                'description': 'سبک و نرم، مناسب دویدن و باشگاه.',
            },
            {
                'category': sport,
                'name': 'آدیداس اولترابوست',
                'brand': 'Adidas',
                'price': 4200000,
                'available_sizes': '39,40,41,42,43',
                'stock': 8,
                'description': 'مناسب پیاده‌روی طولانی و ورزش.',
            },
            {
                'category': casual,
                'name': 'ریبوک کلاسیک',
                'brand': 'Reebok',
                'price': 2800000,
                'available_sizes': '38,39,40,41,42',
                'stock': 12,
                'description': 'راحت و ساده برای استفاده روزانه.',
            },
            {
                'category': formal,
                'name': 'کفش چرم آکسفورد',
                'brand': 'Clarks',
                'price': 5100000,
                'available_sizes': '41,42,43,44',
                'stock': 5,
                'description': 'چرم مشکی، مناسب محل کار و مهمانی.',
            },
        ]

        added = 0
        for item in sample_shoes:
            _, created = Shoe.objects.get_or_create(
                name=item['name'],
                brand=item['brand'],
                defaults=item,
            )
            if created:
                added += 1

        self.stdout.write(self.style.SUCCESS(f'{added} کفش اضافه شد.'))
