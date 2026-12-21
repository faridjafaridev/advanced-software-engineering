<?php
/**
 * api/shared/storage.php — ذخیره‌سازی ساده‌ی JSON با قفل فایل (بدون نیاز به پایگاه داده روی هاست اشتراکی)
 * هر سرویس فایل جداگانه‌ی خودش را دارد؛ سرویس‌ها داده‌ی مشترک ندارند (استقلال داده).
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

    /** فقط خواندن؛ اگر فایل نبود مقدار پیش‌فرض برمی‌گردد */
    public function read()
    {
        if (!is_file($this->file)) { return $this->default; }
        $d = json_decode((string)file_get_contents($this->file), true);
        return is_array($d) ? $d : $this->default;
    }

    /**
     * خواندن ← تغییر ← نوشتن زیر «قفل انحصاری» تا دو درخواست هم‌زمان داده را خراب نکنند.
     * $fn داده را با ارجاع (&$data) می‌گیرد و هر مقداری برگرداند همان از update برمی‌گردد.
     */
    public function update($fn)
    {
        $fh = @fopen($this->file, 'c+');
        if (!$fh) { throw new ApiError(500, 'ذخیره‌سازی در دسترس نیست؛ مجوز نوشتن پوشه‌ی data را بررسی کنید'); }
        flock($fh, LOCK_EX);
        $data = json_decode((string)stream_get_contents($fh), true);
        if (!is_array($data)) { $data = $this->default; }
        try {
            $result = call_user_func_array($fn, array(&$data));
        } catch (Exception $e) {            // اگر تابع خطا داد، چیزی نوشته نمی‌شود و قفل آزاد می‌شود
            flock($fh, LOCK_UN); fclose($fh);
            throw $e;
        }
        ftruncate($fh, 0);
        rewind($fh);
        fwrite($fh, json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
        fflush($fh);
        flock($fh, LOCK_UN);
        fclose($fh);
        return $result;
    }
}
