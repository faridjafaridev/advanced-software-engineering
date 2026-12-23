<?php
/**
 * ======================================================================
 *  ShortLink API — نسخه‌ی 1 (REST)    نقطه‌ی ورود: /api/v1/
 * ======================================================================
 * مسیرها (مستندات کامل: docs/api.html و فایل openapi.json):
 *   GET    /health                 سلامت سرویس                       (عمومی)
 *   POST   /keys                   دریافت کلید API                    (عمومی، محدود به IP)
 *   GET    /me                     اطلاعات کلید                       (نیازمند کلید)
 *   POST   /links                  ساخت لینک کوتاه                    (نیازمند کلید)  → 201
 *   GET    /links                  فهرست لینک‌های من                 (نیازمند کلید)
 *   GET    /links/{code}           جزئیات یک لینک                    (نیازمند کلید)
 *   DELETE /links/{code}           حذف لینک                          (نیازمند کلید)  → 204
 *   GET    /links/{code}/stats     آمار کلیک                         (نیازمند کلید)
 *   GET    /openapi.json           قرارداد API (OpenAPI 3)            (عمومی)
 * خود لینک کوتاه (GET /s/{code}) در redirect.php کار می‌کند، نه اینجا.
 */
require_once __DIR__ . '/../lib/bootstrap.php';

/**
 * «محافظ» مسیرها: پردازنده‌ای می‌گیرد و نسخه‌ی محافظت‌شده‌اش را برمی‌گرداند که قبل از اجرا
 *   ۱) کلید API را بررسی می‌کند (401)   ۲) سقف نرخ را اعمال می‌کند (429)   ۳) رکورد کلید را به پردازنده می‌دهد.
 * (الگوی Decorator / Middleware — منطق امنیت یک‌جا نوشته شده و روی هر مسیر سوار می‌شود)
 */
function protect($handler)
{
    return function ($req, $params) use ($handler) {
        $key = ls_auth_require();
        ls_rate_apply($key['id']);
        return call_user_func($handler, $req, $params, $key);
    };
}

/** عدد صحیح از query با حد پایین و بالا */
function int_param($req, $name, $default, $min, $max)
{
    $v = $req->q($name, $default);
    if (!preg_match('/^\d+$/', (string)$v)) { throw new ApiError(422, 'validation_error', 'پارامتر ' . $name . ' باید عدد صحیح باشد', array($name => 'عدد صحیح')); }
    return max($min, min($max, (int)$v));
}

$router = new Router();

// ---------- عمومی ----------
$router->get('/', function ($req) {
    Response::json(array('name' => 'ShortLink API', 'version' => LS_VERSION, 'status' => 'ok',
        '_links' => array('docs' => array('href' => ls_base_url() . '/docs/api.html'), 'openapi' => array('href' => ls_base_url() . '/api/v1/openapi.json'))));
});

$router->get('/health', function ($req) {
    Response::json(array('status' => 'ok', 'version' => LS_VERSION, 'time' => ls_now()));
});

$router->get('/openapi.json', function ($req) {
    $spec = json_decode(file_get_contents(__DIR__ . '/openapi.json'), true);
    $spec['servers'] = array(array('url' => ls_base_url() . '/api/v1'));   // آدرس واقعی همین سایت
    Response::json($spec);
});

// دریافت کلید API (محدود به ۱۰ بار در ساعت برای هر IP)
$router->post('/keys', function ($req) {
    $b = $req->json();
    $name = (isset($b['name']) && is_string($b['name'])) ? trim($b['name']) : '';
    $email = (isset($b['email']) && is_string($b['email'])) ? trim($b['email']) : '';
    $errors = array();
    $len = function_exists('mb_strlen') ? mb_strlen($name, 'UTF-8') : strlen($name);
    if ($len < 3 || $len > 60) { $errors['name'] = 'نام باید ۳ تا ۶۰ نویسه باشد'; }
    if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) { $errors['email'] = 'ایمیل معتبر نیست'; }
    if ($errors) { throw new ApiError(422, 'validation_error', 'ورودی نامعتبر است', $errors); }

    // محدودیت نرخ فقط برای درخواست‌های «معتبر» حساب می‌شود (خطای ورودی سهمیه‌ی IP را مصرف نمی‌کند)
    $rl = ls_rate_hit('ip-' . ls_short_hash(ls_client_ip()), LS_KEYS_PER_IP_PER_HOUR, 3600);
    if (!$rl['allowed']) { Response::addHeader('Retry-After', (string)max(1, $rl['reset'] - time())); throw new ApiError(429, 'rate_limited', 'تعداد ساخت کلید از این شبکه بیش از حد مجاز است؛ یک ساعت بعد تلاش کنید'); }


    list($plain, $rec) = ls_key_create($name, $email);
    Response::json(array(
        'id' => $rec['id'], 'name' => $rec['name'], 'api_key' => $plain, 'created_at' => $rec['created_at'],
        'limits' => array('requests_per_minute' => LS_RATE_PER_MINUTE, 'max_links' => LS_MAX_LINKS_PER_KEY),
        'note' => 'این کلید فقط همین یک‌بار نمایش داده می‌شود؛ آن را نگه دارید.',
    ), 201);
});

// ---------- نیازمند کلید ----------
$router->get('/me', protect(function ($req, $params, $key) {
    list($items, $total) = ls_list($key['id'], 1, 0);
    Response::json(array('id' => $key['id'], 'name' => $key['name'], 'key_prefix' => $key['prefix'], 'created_at' => $key['created_at'],
        'usage' => array('links' => $total),
        'limits' => array('requests_per_minute' => LS_RATE_PER_MINUTE, 'max_links' => LS_MAX_LINKS_PER_KEY)));
}));

$router->post('/links', protect(function ($req, $params, $key) {
    $b = $req->json();
    $url   = isset($b['url']) ? $b['url'] : '';
    $alias = (isset($b['alias']) && $b['alias'] !== '') ? $b['alias'] : null;
    $ttl   = isset($b['expires_in_days']) ? $b['expires_in_days'] : null;

    $errors = array();
    $host = isset($_SERVER['HTTP_HOST']) ? preg_replace('/:\d+$/', '', $_SERVER['HTTP_HOST']) : '';
    if (($e = ls_validate_url($url, $host)) !== null) { $errors['url'] = $e; }
    if ($alias !== null && ($e = ls_validate_alias($alias)) !== null) { $errors['alias'] = $e; }
    if ($ttl !== null && (!is_int($ttl) || $ttl < 1 || $ttl > LS_MAX_TTL_DAYS)) { $errors['expires_in_days'] = 'عدد صحیح بین ۱ تا ' . LS_MAX_TTL_DAYS; }
    if ($errors) { throw new ApiError(422, 'validation_error', 'ورودی نامعتبر است', $errors); }

    $link = ls_create($key['id'], $url, $alias, $ttl);
    $out = ls_present($link);
    Response::json($out, 201, array('Location' => $out['_links']['self']['href']));    // 201 Created + Location
}));

$router->get('/links', protect(function ($req, $params, $key) {
    $limit  = int_param($req, 'limit', 20, 1, 100);
    $offset = int_param($req, 'offset', 0, 0, 100000);
    list($items, $total) = ls_list($key['id'], $limit, $offset);
    Response::json(array('total' => $total, 'limit' => $limit, 'offset' => $offset, 'items' => array_map('ls_present', $items)));
}));

$router->get('/links/{code}', protect(function ($req, $params, $key) {
    Response::json(ls_present(ls_get_owned($key['id'], $params['code'])));
}));

$router->delete('/links/{code}', protect(function ($req, $params, $key) {
    ls_delete($key['id'], $params['code']);
    Response::send(204, '', 'text/plain');                // 204 No Content: حذف شد، بدنه‌ای نیست
}));

$router->get('/links/{code}/stats', protect(function ($req, $params, $key) {
    Response::json(ls_stats(ls_get_owned($key['id'], $params['code'])));
}));

$router->run();
