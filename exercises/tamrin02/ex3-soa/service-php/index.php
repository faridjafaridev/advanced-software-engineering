<?php
/**
 * ======================================================================
 *  تمرین ۳ — سرویس مستقل شماره ۱: «سرویس هزینه‌ی ارسال» (Shipping Service)   زبان: PHP
 * ======================================================================
 * وظیفه: گرفتن «شهر مقصد» و «وزن بسته» و برگرداندن هزینه‌ی ارسال و زمان تحویل.
 *
 * استقلال سرویس (اصل SOA): این سرویس از سرویس قیمت‌گذاری (Python) چیزی نمی‌داند.
 * فقط یک قرارداد دارد: ورودی در query string، خروجی JSON با قالب ثابت {ok, service, language, data|error}.
 *
 * عملیات (op):
 *   describe → توضیح قرارداد سرویس
 *   health   → سلامت سرویس
 *   cities   → فهرست شهرهای قابل‌ارسال و منطقه‌ی هرکدام
 *   quote    → city (ضروری) ، weight (کیلوگرم، ضروری، حداکثر ۳۰)
 *
 * مثال:  index.php?op=quote&city=ساری&weight=2.5
 * تعرفه‌ها نمونه‌ی تمرینی هستند (ریال).
 */
declare(strict_types=1);

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');   // اجازه‌ی فراخوانی از صفحه‌ی مصرف‌کننده (حتی روی دامنه‌ی دیگر)
header('Cache-Control: no-store');

const SERVICE_NAME  = 'shipping-service';
const SERVICE_VER   = '1.0.0';
const MAX_WEIGHT_KG = 30;

/** خطای قابل‌نمایش به مشتری (ورودی نامعتبر)؛ کد HTTP همراه آن است */
class ServiceError extends Exception
{
    public $status;
    public function __construct(string $message, int $status = 400)
    {
        parent::__construct($message);
        $this->status = $status;
    }
}

/** تعرفه‌ی هر منطقه: هزینه‌ی پایه (شامل ۱ کیلو)، هزینه‌ی هر کیلوی اضافه، زمان تحویل */
function zones(): array
{
    return [
        1 => ['name' => 'داخل استان مازندران', 'base' => 400000,  'per_kg' => 60000,  'days' => '۱ تا ۲ روز'],
        2 => ['name' => 'تهران و استان‌های همجوار', 'base' => 700000,  'per_kg' => 90000,  'days' => '۲ تا ۳ روز'],
        3 => ['name' => 'سایر استان‌ها', 'base' => 1000000, 'per_kg' => 130000, 'days' => '۳ تا ۵ روز'],
    ];
}

/** شهر ← شماره‌ی منطقه */
function cities(): array
{
    return [
        'ساری' => 1, 'بابل' => 1, 'آمل' => 1, 'قائمشهر' => 1,
        'تهران' => 2, 'کرج' => 2, 'رشت' => 2, 'قزوین' => 2,
        'اصفهان' => 3, 'شیراز' => 3, 'مشهد' => 3, 'تبریز' => 3, 'اهواز' => 3,
    ];
}

/** تبدیل ارقام فارسی/عربی و جداکننده‌ی اعشار فارسی به قالب استاندارد */
function normalize_number(string $s): string
{
    $fa = ['۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹', '٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩', '٫', '،', ','];
    $en = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '.', '.', '.'];
    return trim(str_replace($fa, $en, $s));
}

/** منطق اصلی (تابع خالص و جدا از لایه‌ی وب): محاسبه‌ی هزینه‌ی ارسال */
function shipping_quote(string $city, float $weightKg): array
{
    $city = trim($city);
    $table = cities();
    if (!isset($table[$city])) {
        throw new ServiceError('شهر پشتیبانی نمی‌شود: ' . $city . ' (فهرست: op=cities)', 422);
    }
    if ($weightKg <= 0 || $weightKg > MAX_WEIGHT_KG) {
        throw new ServiceError('وزن باید بیشتر از ۰ و حداکثر ' . MAX_WEIGHT_KG . ' کیلوگرم باشد', 422);
    }
    $zone     = zones()[$table[$city]];
    $billable = (int)ceil($weightKg);                 // وزن به بالا گرد می‌شود
    $extraKg  = max(0, $billable - 1);                // کیلوی اول در هزینه‌ی پایه است
    $cost     = $zone['base'] + $extraKg * $zone['per_kg'];

    return [
        'city'            => $city,
        'zone'            => $table[$city],
        'zone_name'       => $zone['name'],
        'weight_kg'       => $weightKg,
        'billable_kg'     => $billable,
        'cost'            => $cost,
        'delivery_time'   => $zone['days'],
    ];
}

/** قالب یکسان پاسخ همه‌ی عملیات */
function envelope(bool $ok, $payload): array
{
    $body = ['ok' => $ok, 'service' => SERVICE_NAME, 'language' => 'PHP ' . PHP_VERSION];
    if ($ok) { $body['data'] = $payload; } else { $body['error'] = $payload; }
    return $body;
}

/** ارسال پاسخ JSON و پایان اجرا */
function respond(array $body, int $status = 200): void
{
    http_response_code($status);
    echo json_encode($body, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
    exit;
}

// ---------------------------- مسیریابی عملیات ----------------------------
$op = (string)($_GET['op'] ?? 'describe');

try {
    switch ($op) {
        case 'health':
            respond(envelope(true, ['status' => 'ok', 'version' => SERVICE_VER]));

        case 'describe':
            respond(envelope(true, [
                'name'       => SERVICE_NAME,
                'version'    => SERVICE_VER,
                'operations' => [
                    'health' => 'سلامت سرویس',
                    'cities' => 'فهرست شهرها و مناطق',
                    'quote'  => [
                        'params'  => ['city (ضروری)', 'weight (کیلوگرم، ضروری، حداکثر ' . MAX_WEIGHT_KG . ')'],
                        'returns' => ['cost', 'delivery_time', 'zone_name', 'billable_kg'],
                    ],
                ],
            ]));

        case 'cities':
            $list = [];
            foreach (cities() as $name => $z) {
                $list[] = ['city' => $name, 'zone' => $z, 'zone_name' => zones()[$z]['name']];
            }
            respond(envelope(true, $list));

        case 'quote':
            if (!isset($_GET['city']) || !isset($_GET['weight'])) {
                throw new ServiceError('پارامترهای city و weight ضروری‌اند');
            }
            $w = normalize_number((string)$_GET['weight']);
            if (!is_numeric($w)) {
                throw new ServiceError('weight باید عدد باشد');
            }
            respond(envelope(true, shipping_quote((string)$_GET['city'], (float)$w)));

        default:
            throw new ServiceError('عملیات ناشناخته: ' . $op, 404);
    }
} catch (ServiceError $e) {
    respond(envelope(false, $e->getMessage()), $e->status);
} catch (Throwable $e) {
    respond(envelope(false, 'خطای داخلی سرویس'), 500);   // جزئیات خطا را به مشتری نشان نمی‌دهیم
}
