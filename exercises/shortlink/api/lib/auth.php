<?php
/**
 * api/lib/auth.php — کلید API: ساخت، ذخیره‌ی امن و احراز هویت
 *
 * امنیت: خودِ کلید هرگز ذخیره نمی‌شود؛ فقط «هش SHA-256» آن. پس اگر فایل data لو برود، کلیدهای واقعی لو نمی‌روند
 * (مثل رمز عبور). کلید فقط یک‌بار هنگام ساخت به کاربر نشان داده می‌شود.
 */

function ls_keys_store()
{
    return new JsonStore(LS_DATA_DIR . '/keys.json', array('keys' => array()));
}

/** ساخت کلید جدید. خروجی: [متن کلید (فقط همین یک‌بار)، رکورد ذخیره‌شده] */
function ls_key_create($name, $email)
{
    $plain  = 'sk_' . bin2hex(random_bytes(16));              // مثل sk_9f2c…  (۳۲ نویسه‌ی تصادفی)
    $hash   = hash('sha256', $plain);
    $record = array(
        'id'         => 'key_' . substr($hash, 0, 10),
        'name'       => $name,
        'email'      => $email,
        'prefix'     => substr($plain, 0, 7),                 // برای نمایش در فهرست‌ها (sk_9f2c1)
        'created_at' => ls_now(),
    );
    ls_keys_store()->update(function (&$d) use ($hash, $record) { $d['keys'][$hash] = $record; return true; });
    return array($plain, $record);
}

/** خواندن کلید از هدر Authorization: Bearer … یا X-API-Key (برای هاست‌هایی که Authorization را حذف می‌کنند) */
function ls_auth_token()
{
    $h = '';
    if (isset($_SERVER['HTTP_AUTHORIZATION'])) { $h = $_SERVER['HTTP_AUTHORIZATION']; }
    elseif (isset($_SERVER['REDIRECT_HTTP_AUTHORIZATION'])) { $h = $_SERVER['REDIRECT_HTTP_AUTHORIZATION']; }
    if (stripos($h, 'Bearer ') === 0) { return trim(substr($h, 7)); }
    if (!empty($_SERVER['HTTP_X_API_KEY'])) { return trim($_SERVER['HTTP_X_API_KEY']); }
    return '';
}

/** احراز هویت: رکورد کلید را برمی‌گرداند یا خطای 401 */
function ls_auth_require()
{
    $token = ls_auth_token();
    if ($token === '') {
        throw new ApiError(401, 'missing_api_key', 'کلید API ارسال نشده است (هدر Authorization: Bearer … یا X-API-Key)');
    }
    $d = ls_keys_store()->read();
    $hash = hash('sha256', $token);
    if (!isset($d['keys'][$hash])) { throw new ApiError(401, 'invalid_api_key', 'کلید API نامعتبر است'); }
    return $d['keys'][$hash];
}
