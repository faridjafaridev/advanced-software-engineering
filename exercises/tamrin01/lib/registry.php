<?php
/**
 * lib/registry.php — «رجیستری سرویس‌ها» (Service Registry)
 *
 * قلب معماری سرویس‌گرا: هر سرویس اینجا «ثبت» می‌شود و مشخصات آن (قرارداد/Contract)
 * شامل نام، توضیح، پارامترها، نسخه و تابع اجراکننده مشخص است.
 * دروازه‌ی API (api.php) فقط همین رجیستری را می‌خواند؛ پس برای افزودن سرویس جدید
 * کافی است یک آیتم به این آرایه اضافه کنی و هیچ جای دیگر تغییر نکند.
 * (کشف سرویس: api.php?action=registry  —  قرارداد OpenAPI: api.php?action=openapi)
 */

declare(strict_types=1);
require_once __DIR__ . '/services.php';
require_once __DIR__ . '/middleware.php';   // برای config()

function service_registry(): array
{
    return [

        'national-code' => [
            'icon'        => '🪪',
            'title'       => 'اعتبارسنجی کد ملی',
            'description' => 'بررسی صحت کد ملی ۱۰ رقمی ایران با الگوریتم رقم کنترل.',
            'min_version' => 1,
            'params'      => [
                ['name' => 'code', 'type' => 'string', 'required' => true, 'example' => '0013542419'],
            ],
            'handler' => function (array $p): array {
                return validate_national_code($p['code']);
            },
        ],

        'date' => [
            'icon'        => '📅',
            'title'       => 'تبدیل تاریخ شمسی/میلادی',
            'description' => 'تبدیل تاریخ با فرمت YYYY-MM-DD. پارامتر to: jalali یا gregorian.',
            'min_version' => 1,
            'params'      => [
                ['name' => 'date', 'type' => 'string', 'required' => true, 'example' => '2026-11-25'],
                ['name' => 'to',   'type' => 'string', 'required' => true, 'example' => 'jalali'],
            ],
            'handler' => function (array $p): array {
                if (!preg_match('/^(\d{1,4})-(\d{1,2})-(\d{1,2})$/', $p['date'], $m)) {
                    throw new InvalidArgumentException('فرمت تاریخ باید YYYY-MM-DD باشد');
                }
                $y = (int)$m[1]; $mo = (int)$m[2]; $d = (int)$m[3];
                if ($mo < 1 || $mo > 12 || $d < 1 || $d > 31) {
                    throw new InvalidArgumentException('ماه یا روز نامعتبر است');
                }
                if ($p['to'] === 'jalali') {
                    $r = gregorian_to_jalali($y, $mo, $d);
                } elseif ($p['to'] === 'gregorian') {
                    $r = jalali_to_gregorian($y, $mo, $d);
                } else {
                    throw new InvalidArgumentException('پارامتر to باید jalali یا gregorian باشد');
                }
                return ['input' => $p['date'], 'to' => $p['to'],
                        'result' => sprintf('%04d-%02d-%02d', $r[0], $r[1], $r[2])];
            },
        ],

        'words' => [
            'icon'        => '🔤',
            'title'       => 'عدد به حروف فارسی',
            'description' => 'تبدیل عدد صحیح (تا ۱۵ رقم) به حروف؛ مناسب مبلغ فاکتور و چک.',
            'min_version' => 1,
            'params'      => [
                ['name' => 'n', 'type' => 'integer', 'required' => true, 'example' => '1250000'],
            ],
            'handler' => function (array $p): array {
                $n = filter_var($p['n'], FILTER_VALIDATE_INT);
                if ($n === false) {
                    throw new InvalidArgumentException('پارامتر n باید عدد صحیح باشد');
                }
                if ($n >= 1000000000000000 || $n <= -1000000000000000) {
                    throw new InvalidArgumentException('عدد خیلی بزرگ است');
                }
                return ['number' => $n, 'words' => number_to_words($n)];
            },
        ],

        // ---- سرویس‌های جدید: فقط از نسخه ۲ به بعد (نمونه‌ی Versioning) ----
        'card' => [
            'icon'        => '💳',
            'title'       => 'اعتبارسنجی شماره کارت',
            'description' => 'بررسی شماره کارت ۱۶ رقمی بانکی با الگوریتم Luhn.',
            'min_version' => 2,
            'params'      => [
                ['name' => 'number', 'type' => 'string', 'required' => true, 'example' => '6037991899971232'],
            ],
            'handler' => function (array $p): array {
                return validate_card_number($p['number']);
            },
        ],

        'iban' => [
            'icon'        => '🏦',
            'title'       => 'اعتبارسنجی شماره شبا',
            'description' => 'بررسی شماره شبا (IR + ۲۴ رقم) با الگوریتم mod-97.',
            'min_version' => 2,
            'params'      => [
                ['name' => 'iban', 'type' => 'string', 'required' => true, 'example' => 'IR050170000000123456789012'],
            ],
            'handler' => function (array $p): array {
                return validate_iban($p['iban']);
            },
        ],
        // ---- سرویس ترکیبی (Composition): از چند سرویس دیگر استفاده می‌کند — نمونه‌ی Reusability ----
        'invoice' => [
            'icon'        => '🧾',
            'title'       => 'خلاصه‌ی فاکتور (سرویس ترکیبی)',
            'description' => 'مبلغ را به حروف می‌نویسد، تاریخ شمسی را به میلادی تبدیل می‌کند و (اختیاری) کارت پرداخت را بررسی می‌کند. این سرویس خودش منطقی ندارد؛ سه سرویس موجود را دوباره‌استفاده می‌کند.',
            'min_version' => 2,
            'params'      => [
                ['name' => 'amount', 'type' => 'integer', 'required' => true,  'example' => '12500000'],
                ['name' => 'date',   'type' => 'string',  'required' => true,  'example' => '1405-09-04'],
                ['name' => 'card',   'type' => 'string',  'required' => false, 'example' => ''],
            ],
            'handler' => function (array $p): array {
                $words = call_service('words', ['n' => $p['amount']]);                       // استفاده‌ی مجدد از سرویس words
                $date  = call_service('date', ['date' => $p['date'], 'to' => 'gregorian']);  // استفاده‌ی مجدد از سرویس date
                $out = [
                    'amount'         => $words['number'],
                    'amount_words'   => $words['words'] . ' ریال',
                    'jalali_date'    => $p['date'],
                    'gregorian_date' => $date['result'],
                ];
                if (!empty($p['card'])) {                                                    // استفاده‌ی مجدد از سرویس card
                    $out['card'] = call_service('card', ['number' => $p['card']]);
                }
                return $out;
            },
        ],
    ];
}

/**
 * فراخوانی یک سرویس از داخل سرویس دیگر (Service Composition).
 * به‌جای کپی کردن کد، سرویس را با نامش از رجیستری پیدا و اجرا می‌کنیم.
 */
function call_service(string $name, array $params): array
{
    $reg = service_registry();
    if (!isset($reg[$name])) {
        throw new InvalidArgumentException("سرویس «{$name}» وجود ندارد");
    }
    return ($reg[$name]['handler'])($params);
}

/** نسخه‌ی عمومی رجیستری (بدون تابع‌ها) برای نمایش به مصرف‌کننده‌ها — «کشف سرویس» */
function public_catalog(): array
{
    $out = [];
    foreach (service_registry() as $name => $s) {
        $out[] = [
            'name'        => $name,
            'icon'        => $s['icon'] ?? '⚙️',
            'title'       => $s['title'],
            'description' => $s['description'],
            'min_version' => $s['min_version'],
            'params'      => $s['params'],
            'endpoint'    => 'api.php?action=' . $name,
        ];
    }
    return $out;
}

/** ساخت خودکار «قرارداد سرویس» به فرمت OpenAPI 3 از روی رجیستری (معادل WSDL در دنیای REST) */
function openapi_spec(string $baseUrl): array
{
    $paths = [];
    foreach (service_registry() as $name => $s) {
        $params = [];
        foreach ($s['params'] as $p) {
            $params[] = [
                'name' => $p['name'], 'in' => 'query', 'required' => $p['required'],
                'schema' => ['type' => $p['type']], 'example' => $p['example'],
            ];
        }
        $paths['/api.php?action=' . $name] = ['get' => [
            'summary'     => $s['title'],
            'description' => $s['description'] . ' (از نسخه ' . $s['min_version'] . ')',
            'parameters'  => $params,
            'responses'   => [
                '200' => ['description' => 'موفق'],
                '400' => ['description' => 'ورودی نامعتبر'],
                '401' => ['description' => 'کلید API نامعتبر'],
                '429' => ['description' => 'تعداد درخواست بیش از حد مجاز'],
            ],
        ]];
    }
    return [
        'openapi' => '3.0.3',
        'info'    => ['title' => 'Persian Utility Service', 'version' => (string)config('app_version'),
                      'description' => 'سرویس ابزارهای فارسی (تمرین مهندسی نرم‌افزار پیشرفته)'],
        'servers' => [['url' => $baseUrl]],
        'paths'   => $paths,
    ];
}
