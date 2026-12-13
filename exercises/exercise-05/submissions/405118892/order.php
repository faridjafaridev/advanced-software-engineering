<?php
/**
 * OrderService - سرویس سفارش (مصرف‌کننده سرویس) - زبان PHP
 * این سرویس برای محاسبه مالیات، سرویس TaxService (C#) را از طریق HTTP/JSON صدا می‌زند.
 *
 * نمونه فراخوانی: order.php?price=100000&qty=3
 */

header('Content-Type: application/json; charset=utf-8');

// آدرس سرویس C# (در صورت نیاز تغییر دهید)
const TAX_SERVICE_URL = 'http://localhost:5001/api/tax';

// ۱) دریافت و اعتبارسنجی ورودی
$price = isset($_GET['price']) ? (float)$_GET['price'] : 0;
$qty   = isset($_GET['qty'])   ? (int)$_GET['qty']     : 1;

if ($price <= 0 || $qty <= 0) {
    http_response_code(400);
    echo json_encode(
        ['error' => 'price and qty must be positive'],
        JSON_UNESCAPED_UNICODE
    );
    exit;
}

// ۲) محاسبه جمع جزء
$subtotal = $price * $qty;

// ۳) فراخوانی سرویس C# برای محاسبه مالیات
$url = TAX_SERVICE_URL . '?amount=' . $subtotal;

$ch = curl_init($url);
curl_setopt_array($ch, [
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT        => 5,
]);
$response = curl_exec($ch);
$status   = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

// ۴) مدیریت خطا در صورت در دسترس نبودن سرویس C#
if ($response === false || $status !== 200) {
    http_response_code(502);
    echo json_encode(
        ['error' => 'Tax service is unavailable'],
        JSON_UNESCAPED_UNICODE
    );
    exit;
}

$taxData = json_decode($response, true);

// ۵) ساخت پاسخ نهایی
echo json_encode([
    'service'        => 'OrderService (PHP)',
    'price'          => $price,
    'quantity'       => $qty,
    'subtotal'       => $subtotal,
    'tax'            => $taxData['tax'],
    'total'          => $taxData['total'],
    'called_service' => $taxData['service'],
], JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
