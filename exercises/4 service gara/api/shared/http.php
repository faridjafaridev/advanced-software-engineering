<?php
/**
 * api/shared/http.php — هسته‌ی مشترک سرویس‌های REST: Request، Response، Router، ApiError
 * هر سه سرویس REST (catalog / shipping / orders) از همین کلاس‌ها استفاده می‌کنند؛ کد مسیریابی فقط یک بار نوشته شده است.
 */

/** خطای قابل‌نمایش به مشتری؛ کد وضعیت HTTP همراه آن است (مثلاً 404 یا 422) */
class ApiError extends Exception
{
    public $status;
    public $details;
    public function __construct($status, $message, $details = null)
    {
        parent::__construct($message);
        $this->status  = $status;
        $this->details = $details;
    }
}

/** نمایش یک درخواست HTTP ورودی */
class Request
{
    public $method;
    public $path;    // مسیر نسبت به همان سرویس، مثل /products/3
    public $query;
    private $rawBody;

    public static function capture()
    {
        $r = new Request();
        $r->method  = strtoupper(isset($_SERVER['REQUEST_METHOD']) ? $_SERVER['REQUEST_METHOD'] : 'GET');
        $r->query   = $_GET;
        $r->path    = self::resolvePath();
        $r->rawBody = file_get_contents('php://input');
        return $r;
    }

    /** مسیر درخواست را نسبت به پوشه‌ی سرویس حساب می‌کند (هم با mod_rewrite و هم با index.php/... کار می‌کند) */
    private static function resolvePath()
    {
        $uri  = rawurldecode((string)parse_url(isset($_SERVER['REQUEST_URI']) ? $_SERVER['REQUEST_URI'] : '/', PHP_URL_PATH));
        $base = rtrim(str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])), '/');   // مثل /api/catalog
        if ($base !== '' && strpos($uri, $base) === 0) { $uri = substr($uri, strlen($base)); }
        if (strpos($uri, '/index.php') === 0) { $uri = substr($uri, strlen('/index.php')); }
        return '/' . trim($uri, '/');
    }

    /** بدنه‌ی JSON درخواست به‌صورت آرایه */
    public function body()
    {
        if ($this->rawBody === '' || $this->rawBody === false) { return array(); }
        $d = json_decode($this->rawBody, true);
        if (!is_array($d)) { throw new ApiError(400, 'بدنه‌ی درخواست باید JSON معتبر باشد'); }
        return $d;
    }

    /** مقدار یک پارامتر query (یا پیش‌فرض) */
    public function q($key, $default = null)
    {
        return (isset($this->query[$key]) && $this->query[$key] !== '') ? $this->query[$key] : $default;
    }
}

/** ساخت و ارسال پاسخ HTTP */
class Response
{
    public static function send($status, $body, $contentType, $headers = array())
    {
        http_response_code($status);
        header('Content-Type: ' . $contentType);
        header('Cache-Control: no-store');
        header('Access-Control-Allow-Origin: *');
        header('Access-Control-Allow-Methods: GET, POST, DELETE, OPTIONS');
        header('Access-Control-Allow-Headers: Content-Type, SOAPAction');
        header('Access-Control-Expose-Headers: Location');
        foreach ($headers as $k => $v) { header($k . ': ' . $v); }
        echo $body;
        exit;
    }

    public static function json($data, $status = 200, $headers = array())
    {
        self::send($status, json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT),
                   'application/json; charset=utf-8', $headers);
    }

    /** قالب یکسان خطا در همه‌ی سرویس‌ها: {"error": {"status", "message", "details"}} */
    public static function error($status, $message, $details = null, $headers = array())
    {
        self::json(array('error' => array('status' => $status, 'message' => $message, 'details' => $details)), $status, $headers);
    }
}

/** مسیریاب ساده: (روش HTTP + الگوی مسیر) ← تابع پردازنده. الگو می‌تواند {id} داشته باشد */
class Router
{
    private $routes = array();

    public function add($method, $pattern, $handler)
    {
        // {id} → گروه نام‌دار در عبارت منظم
        $regex = '#^' . preg_replace('#\{(\w+)\}#', '(?P<$1>[^/]+)', $pattern) . '$#u';
        $this->routes[] = array(strtoupper($method), $regex, $handler);
        return $this;
    }
    public function get($p, $h)    { return $this->add('GET', $p, $h); }
    public function post($p, $h)   { return $this->add('POST', $p, $h); }
    public function delete($p, $h) { return $this->add('DELETE', $p, $h); }

    public function dispatch($req)
    {
        if ($req->method === 'OPTIONS') { Response::send(204, '', 'text/plain'); }   // pre-flight مرورگر
        $allowed = array();
        foreach ($this->routes as $r) {
            if (preg_match($r[1], $req->path, $m)) {
                if ($r[0] === $req->method || ($req->method === 'HEAD' && $r[0] === 'GET')) {
                    $params = array();
                    foreach ($m as $k => $v) { if (!is_int($k)) { $params[$k] = $v; } }
                    return call_user_func($r[2], $req, $params);
                }
                $allowed[] = $r[0];
            }
        }
        if ($allowed) {   // مسیر هست ولی روش اشتباه است → 405
            $allow = implode(', ', array_unique($allowed));
            Response::error(405, 'این روش برای این مسیر مجاز نیست', array('allowed' => $allow), array('Allow' => $allow));
        }
        Response::error(404, 'مسیر پیدا نشد: ' . $req->path);
    }

    /** اجرای کامل: گرفتن درخواست، مسیریابی و تبدیل هر خطا به پاسخ JSON مناسب */
    public function run()
    {
        try {
            $this->dispatch(Request::capture());
        } catch (ApiError $e) {
            Response::error($e->status, $e->getMessage(), $e->details);
        } catch (Throwable $e) {
            Response::error(500, 'خطای داخلی سرویس');   // جزئیات خطا به مشتری نشان داده نمی‌شود
        }
    }
}
