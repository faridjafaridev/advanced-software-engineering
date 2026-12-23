<?php
/**
 * api/lib/http.php — هسته‌ی وب: ApiError، Request، Response و Router
 * (الگوی «مسیریاب» یک‌بار نوشته شده و برای همه‌ی مسیرهای API استفاده می‌شود.)
 */

/** خطای قابل‌نمایش به مشتری. code = کد ماشینی (مثل alias_taken) ، message = پیام فارسی برای انسان */
class ApiError extends Exception
{
    public $status;
    public $errorCode;
    public $details;
    public function __construct($status, $errorCode, $message, $details = null)
    {
        parent::__construct($message);
        $this->status    = $status;
        $this->errorCode = $errorCode;
        $this->details   = $details;
    }
}

/** یک درخواست HTTP ورودی */
class Request
{
    public $method;
    public $path;     // نسبت به پوشه‌ی /api/v1 ، مثل /links/abc123
    public $query;
    private $rawBody;

    public static function capture()
    {
        $r = new Request();
        $r->method  = strtoupper(isset($_SERVER['REQUEST_METHOD']) ? $_SERVER['REQUEST_METHOD'] : 'GET');
        $r->query   = $_GET;
        $r->rawBody = file_get_contents('php://input');
        $uri  = rawurldecode((string)parse_url(isset($_SERVER['REQUEST_URI']) ? $_SERVER['REQUEST_URI'] : '/', PHP_URL_PATH));
        $base = rtrim(str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'])), '/');   // مثل /api/v1
        if ($base !== '' && strpos($uri, $base) === 0) { $uri = substr($uri, strlen($base)); }
        if (strpos($uri, '/index.php') === 0) { $uri = substr($uri, strlen('/index.php')); }
        $r->path = '/' . trim($uri, '/');
        return $r;
    }

    /** بدنه‌ی JSON به‌صورت آرایه؛ اگر JSON نامعتبر بود خطای 400 */
    public function json()
    {
        if ($this->rawBody === '' || $this->rawBody === false) { return array(); }
        $d = json_decode($this->rawBody, true);
        if (!is_array($d)) { throw new ApiError(400, 'invalid_json', 'بدنه‌ی درخواست باید JSON معتبر باشد'); }
        return $d;
    }

    public function q($key, $default = null)
    {
        return (isset($this->query[$key]) && $this->query[$key] !== '') ? $this->query[$key] : $default;
    }
}

/** ساخت و ارسال پاسخ */
class Response
{
    /** هدرهای اضافه که تا لحظه‌ی ارسال جمع می‌شوند (مثل X-RateLimit-*) */
    private static $extra = array();
    public static function addHeader($name, $value) { self::$extra[$name] = $value; }

    public static function send($status, $body, $contentType, $headers = array())
    {
        http_response_code($status);
        header('Content-Type: ' . $contentType);
        header('Cache-Control: no-store');
        // CORS: سایت‌های دیگر هم می‌توانند از مرورگر API را صدا بزنند
        header('Access-Control-Allow-Origin: *');
        header('Access-Control-Allow-Methods: GET, POST, DELETE, OPTIONS');
        header('Access-Control-Allow-Headers: Authorization, X-API-Key, Content-Type');
        header('Access-Control-Expose-Headers: Location, X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset, Retry-After');
        foreach (array_merge(self::$extra, $headers) as $k => $v) { header($k . ': ' . $v); }
        echo $body;
        exit;
    }

    public static function json($data, $status = 200, $headers = array())
    {
        self::send($status, json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT),
                   'application/json; charset=utf-8', $headers);
    }

    /** قالب یکسان خطا: {"error": {"status", "code", "message", "details"}} */
    public static function error($status, $code, $message, $details = null, $headers = array())
    {
        $err = array('status' => $status, 'code' => $code, 'message' => $message);
        if ($details !== null) { $err['details'] = $details; }
        self::json(array('error' => $err), $status, $headers);
    }
}

/** مسیریاب: (روش HTTP + الگوی مسیر مثل /links/{code}) ← تابع پردازنده */
class Router
{
    private $routes = array();

    public function add($method, $pattern, $handler)
    {
        $regex = '#^' . preg_replace('#\{(\w+)\}#', '(?P<$1>[^/]+)', $pattern) . '$#u';
        $this->routes[] = array(strtoupper($method), $regex, $handler);
        return $this;
    }
    public function get($p, $h)    { return $this->add('GET', $p, $h); }
    public function post($p, $h)   { return $this->add('POST', $p, $h); }
    public function delete($p, $h) { return $this->add('DELETE', $p, $h); }

    public function dispatch($req)
    {
        if ($req->method === 'OPTIONS') { Response::send(204, '', 'text/plain'); }    // pre-flight مرورگر
        $allowed = array();
        foreach ($this->routes as $r) {
            if (preg_match($r[1], $req->path, $m)) {
                if ($r[0] === $req->method) {
                    $params = array();
                    foreach ($m as $k => $v) { if (!is_int($k)) { $params[$k] = $v; } }
                    return call_user_func($r[2], $req, $params);
                }
                $allowed[] = $r[0];
            }
        }
        if ($allowed) {
            $allow = implode(', ', array_unique($allowed));
            Response::error(405, 'method_not_allowed', 'این روش برای این مسیر مجاز نیست', array('allowed' => $allow), array('Allow' => $allow));
        }
        Response::error(404, 'not_found', 'مسیر پیدا نشد: ' . $req->path);
    }

    /** اجرای کامل؛ هر خطا به پاسخ JSON مناسب تبدیل می‌شود */
    public function run()
    {
        try {
            $this->dispatch(Request::capture());
        } catch (ApiError $e) {
            Response::error($e->status, $e->errorCode, $e->getMessage(), $e->details);
        } catch (Throwable $e) {
            Response::error(500, 'internal_error', 'خطای داخلی سرویس');   // جزئیات خطا به مشتری نشان داده نمی‌شود
        }
    }
}
