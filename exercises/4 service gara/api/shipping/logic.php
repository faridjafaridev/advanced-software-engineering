<?php
/**
 * api/shipping/logic.php — منطق سرویس ارسال (تابع‌های خالص؛ جدا از لایه‌ی وب و قابل‌تست)
 * تعرفه‌ها نمونه‌ی تمرینی‌اند (ریال).
 */

/** تعرفه‌ی هر منطقه: هزینه‌ی پایه (شامل ۱ کیلو)، هر کیلوی اضافه، زمان تحویل */
function shipping_zones()
{
    return array(
        1 => array('name' => 'داخل استان مازندران',   'base' => 400000,  'per_kg' => 60000,  'days' => '۱ تا ۲ روز'),
        2 => array('name' => 'تهران و استان‌های همجوار', 'base' => 700000,  'per_kg' => 90000,  'days' => '۲ تا ۳ روز'),
        3 => array('name' => 'سایر استان‌ها',          'base' => 1000000, 'per_kg' => 130000, 'days' => '۳ تا ۵ روز'),
    );
}

/** شهر ← شماره‌ی منطقه */
function shipping_cities()
{
    return array(
        'ساری' => 1, 'بابل' => 1, 'آمل' => 1, 'قائمشهر' => 1,
        'تهران' => 2, 'کرج' => 2, 'رشت' => 2, 'قزوین' => 2,
        'اصفهان' => 3, 'شیراز' => 3, 'مشهد' => 3, 'تبریز' => 3, 'اهواز' => 3,
    );
}

/** محاسبه‌ی هزینه؛ ورودی نامعتبر → ApiError با کد 422 */
function shipping_quote($city, $weightKg)
{
    $city  = trim($city);
    $table = shipping_cities();
    if (!isset($table[$city])) { throw new ApiError(422, 'ارسال به شهر «' . $city . '» پشتیبانی نمی‌شود'); }
    if (!($weightKg > 0 && $weightKg <= 30)) { throw new ApiError(422, 'وزن باید بیشتر از صفر و حداکثر ۳۰ کیلوگرم باشد'); }

    $zone     = shipping_zones();
    $zone     = $zone[$table[$city]];
    $billable = (int)ceil($weightKg);          // وزن به بالا گرد می‌شود
    $extraKg  = max(0, $billable - 1);         // کیلوی اول در هزینه‌ی پایه است
    return array(
        'city' => $city, 'zone' => $table[$city], 'zone_name' => $zone['name'],
        'weight_kg' => (float)$weightKg, 'billable_kg' => $billable,
        'cost' => $zone['base'] + $extraKg * $zone['per_kg'], 'delivery_time' => $zone['days'],
    );
}
