<?php
/**
 * api/lib/storage.php — ذخیره‌سازی JSON با قفل فایل (جایگزین ساده‌ی پایگاه داده روی هاست اشتراکی)
 * قفل انحصاری (LOCK_EX) تضمین می‌کند دو درخواست هم‌زمان داده‌ی یکدیگر را خراب نکنند.
 */
class JsonStore
{
    private $file;
    private $default;

    public function __construct($file, $default)
    {
        $this->file    = $file;
        $this->default = $default;
        $dir = dirname($file);
        if (!is_dir($dir)) { @mkdir($dir, 0755, true); }
    }

    /** فقط خواندن */
    public function read()
    {
        if (!is_file($this->file)) { return $this->default; }
        $d = json_decode((string)file_get_contents($this->file), true);
        return is_array($d) ? $d : $this->default;
    }

    /** خواندن ← تغییر ← نوشتن زیر قفل. $fn داده را با ارجاع می‌گیرد و مقدارش برگردانده می‌شود */
    public function update($fn)
    {
        $fh = @fopen($this->file, 'c+');
        if (!$fh) { throw new ApiError(500, 'storage_unavailable', 'ذخیره‌سازی در دسترس نیست (مجوز نوشتن پوشه‌ی data را بررسی کنید)'); }
        flock($fh, LOCK_EX);
        $data = json_decode((string)stream_get_contents($fh), true);
        if (!is_array($data)) { $data = $this->default; }
        try {
            $result = call_user_func_array($fn, array(&$data));
        } catch (Exception $e) {            // اگر تابع خطا داد، چیزی نوشته نمی‌شود
            flock($fh, LOCK_UN); fclose($fh);
            throw $e;
        }
        ftruncate($fh, 0);
        rewind($fh);
        fwrite($fh, json_encode($data, JSON_UNESCAPED_UNICODE));
        fflush($fh);
        flock($fh, LOCK_UN);
        fclose($fh);
        return $result;
    }
}
