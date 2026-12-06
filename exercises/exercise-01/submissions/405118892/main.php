<?php
header('Content-Type: application/json; charset=utf-8');

// تابع کمکی برای ارسال پاسخ
function respond($data, $code = 200)
{
    http_response_code($code);
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
    exit;
}

// دریافت ورودی‌ها
$weight = $_GET['weight'] ?? null; // وزن به کیلوگرم
$height = $_GET['height'] ?? null; // قد به سانتی‌متر

// اگر پارامتری ارسال نشده، راهنما نشان بده
if ($weight === null && $height === null) {
    respond([
        'service' => 'وب‌سرویس محاسبه BMI',
        'example' => '?weight=70&height=175',
    ]);
}

// اعتبارسنجی
if (!is_numeric($weight) || !is_numeric($height)) {
    respond(['status' => 'error', 'message' => 'وزن و قد باید عدد باشند'], 400);
}
if ($weight <= 0 || $height <= 0) {
    respond(['status' => 'error', 'message' => 'وزن و قد باید بزرگتر از صفر باشند'], 400);
}

// محاسبه
$heightM = $height / 100;
$bmi = $weight / ($heightM * $heightM);

// دسته‌بندی
if ($bmi < 18.5) {
    $category = 'کمبود وزن';
} elseif ($bmi < 25) {
    $category = 'وزن نرمال';
} elseif ($bmi < 30) {
    $category = 'اضافه وزن';
} else {
    $category = 'چاقی';
}

respond([
    'status'   => 'success',
    'weight'   => (float) $weight,
    'height'   => (float) $height,
    'bmi'      => round($bmi, 1),
    'category' => $category,
]);