<?php
/**
 * api/catalog/seed.php — داده‌ی اولیه‌ی کاتالوگ (قیمت‌ها نمونه و بر حسب ریال)
 * اولین باری که سرویس کار می‌کند، این فهرست در data/catalog.json کپی می‌شود تا موجودی قابل‌تغییر باشد.
 */
function catalog_seed()
{
    return array(
        array('id' => 1,  'name' => 'کتاب «مهندسی نرم‌افزار»',   'category' => 'کتاب',          'price' => 1850000, 'weight_kg' => 0.8,  'stock' => 25,  'icon' => '📘', 'description' => 'مرجع جامع فرایندها و مدل‌های توسعه‌ی نرم‌افزار'),
        array('id' => 2,  'name' => 'کتاب «الگوهای طراحی»',       'category' => 'کتاب',          'price' => 2200000, 'weight_kg' => 0.9,  'stock' => 18,  'icon' => '📗', 'description' => 'الگوهای طراحی شیءگرا با مثال‌های کاربردی'),
        array('id' => 3,  'name' => 'کتاب «معماری سرویس‌گرا»',    'category' => 'کتاب',          'price' => 2450000, 'weight_kg' => 0.7,  'stock' => 12,  'icon' => '📙', 'description' => 'اصول SOA، REST و سرویس‌های وب'),
        array('id' => 4,  'name' => 'دفتر یادداشت A5',            'category' => 'لوازم تحریر',   'price' => 320000,  'weight_kg' => 0.3,  'stock' => 80,  'icon' => '📓', 'description' => 'دفتر ۱۰۰ برگ با جلد سخت'),
        array('id' => 5,  'name' => 'ست خودکار ۵ رنگ',            'category' => 'لوازم تحریر',   'price' => 150000,  'weight_kg' => 0.1,  'stock' => 150, 'icon' => '🖊️', 'description' => 'پنج رنگ روان‌نویس'),
        array('id' => 6,  'name' => 'ماوس بی‌سیم',                'category' => 'لوازم جانبی',   'price' => 1250000, 'weight_kg' => 0.15, 'stock' => 40,  'icon' => '🖱️', 'description' => 'ماوس بی‌سیم ۲٫۴ گیگاهرتز با دقت بالا'),
        array('id' => 7,  'name' => 'کیبورد مکانیکی',             'category' => 'لوازم جانبی',   'price' => 4900000, 'weight_kg' => 1.1,  'stock' => 14,  'icon' => '⌨️', 'description' => 'کیبورد مکانیکی با کلید آبی'),
        array('id' => 8,  'name' => 'هدفون بلوتوثی',              'category' => 'صوتی',          'price' => 3800000, 'weight_kg' => 0.4,  'stock' => 22,  'icon' => '🎧', 'description' => 'هدفون بی‌سیم با حذف نویز'),
        array('id' => 9,  'name' => 'پایه‌ی لپ‌تاپ',              'category' => 'لوازم جانبی',   'price' => 1650000, 'weight_kg' => 0.9,  'stock' => 30,  'icon' => '💻', 'description' => 'پایه‌ی آلومینیومی تاشو'),
        array('id' => 10, 'name' => 'فلش ۶۴ گیگابایت',            'category' => 'لوازم جانبی',   'price' => 780000,  'weight_kg' => 0.02, 'stock' => 100, 'icon' => '💾', 'description' => 'فلش USB 3.0'),
        array('id' => 11, 'name' => 'چراغ مطالعه‌ی LED',          'category' => 'لوازم تحریر',   'price' => 1100000, 'weight_kg' => 0.5,  'stock' => 35,  'icon' => '💡', 'description' => 'چراغ رومیزی با سه سطح نور'),
        array('id' => 12, 'name' => 'کیف لپ‌تاپ',                 'category' => 'لوازم جانبی',   'price' => 2900000, 'weight_kg' => 0.8,  'stock' => 3,   'icon' => '🎒', 'description' => 'کیف ضدآب تا ۱۵٫۶ اینچ'),
    );
}
