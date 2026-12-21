<?php
/**
 * api/shared/client.php — «مشتری سرویس» (ServiceClient): سرویس‌ها با این کلاس یکدیگر را صدا می‌زنند
 * هم REST (JSON) و هم SOAP (XML) را پشتیبانی می‌کند و هر فراخوانی را در «trace» ثبت می‌کند؛
 * به همین دلیل صفحه می‌تواند نشان دهد یک سفارش از کدام سرویس‌ها گذشته است.
 */
class ServiceClient
{
    /** فهرست فراخوانی‌های انجام‌شده: service / protocol / operation / status / ms */
    public $trace = array();
    private $timeout;
    private $verifyTls;

    public function __construct($timeout = null, $verifyTls = null)
    {
        // مقدار پیش‌فرض از api/shared/config.php خوانده می‌شود
        $this->timeout   = $timeout === null ? SHOP_HTTP_TIMEOUT : $timeout;
        $this->verifyTls = $verifyTls === null ? SHOP_VERIFY_TLS : $verifyTls;
    }

    /** سطح پایین: یک درخواست HTTP. خروجی: [کد وضعیت، متن پاسخ، زمان به میلی‌ثانیه] */
    public function request($method, $url, $body = null, $headers = array())
    {
        $t0 = microtime(true);
        if (function_exists('curl_init')) {
            $ch = curl_init($url);
            curl_setopt_array($ch, array(
                CURLOPT_CUSTOMREQUEST  => $method,
                CURLOPT_RETURNTRANSFER => true,
                CURLOPT_TIMEOUT        => $this->timeout,
                CURLOPT_CONNECTTIMEOUT => 4,
                CURLOPT_HTTPHEADER     => $headers,
                CURLOPT_SSL_VERIFYPEER => $this->verifyTls,
                CURLOPT_SSL_VERIFYHOST => $this->verifyTls ? 2 : 0,
            ));
            if ($body !== null) { curl_setopt($ch, CURLOPT_POSTFIELDS, $body); }
            $resp   = curl_exec($ch);
            $status = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
            $err    = curl_error($ch);
            curl_close($ch);
            if ($resp === false) { throw new ApiError(502, 'ارتباط با سرویس برقرار نشد: ' . $err); }
        } else {   // اگر cURL نبود، از stream های PHP استفاده می‌کنیم
            $ctx = stream_context_create(array('http' => array(
                'method' => $method, 'header' => implode("\r\n", $headers),
                'content' => $body === null ? '' : $body, 'timeout' => $this->timeout, 'ignore_errors' => true)));
            $resp = @file_get_contents($url, false, $ctx);
            if ($resp === false) { throw new ApiError(502, 'ارتباط با سرویس برقرار نشد'); }
            $status = 200;
            if (isset($http_response_header[0]) && preg_match('#\s(\d{3})\s#', $http_response_header[0], $m)) { $status = (int)$m[1]; }
        }
        return array($status, (string)$resp, (int)round((microtime(true) - $t0) * 1000));
    }

    /** فراخوانی یک سرویس REST با JSON. خروجی: داده‌ی رمزگشایی‌شده. خطای 4xx همان کد را حفظ می‌کند، 5xx → 502 */
    public function json($service, $operation, $method, $url, $payload = null)
    {
        $headers = array('Accept: application/json');
        $body = null;
        if ($payload !== null) {
            $body = json_encode($payload, JSON_UNESCAPED_UNICODE);
            $headers[] = 'Content-Type: application/json';
        }
        list($status, $text, $ms) = $this->request($method, $url, $body, $headers);
        $this->trace[] = array('service' => $service, 'protocol' => 'REST', 'operation' => $operation, 'status' => $status, 'ms' => $ms);

        $data = json_decode($text, true);
        if ($status >= 400) {
            $msg = (is_array($data) && isset($data['error']['message'])) ? $data['error']['message'] : 'خطا در سرویس ' . $service;
            throw new ApiError($status >= 500 ? 502 : $status, $msg, array('service' => $service));
        }
        if (!is_array($data)) { throw new ApiError(502, 'پاسخ سرویس ' . $service . ' JSON نیست'); }
        return $data;
    }

    /** فراخوانی یک سرویس SOAP. خروجی: آرایه‌ی فیلدهای پاسخ (همه رشته). خطای Fault → ApiError */
    public function soap($service, $endpoint, $namespace, $operation, $params)
    {
        $xml     = soap_envelope_xml($namespace, $operation, $params);
        $headers = array('Content-Type: text/xml; charset=utf-8', 'SOAPAction: "' . $namespace . '#' . $operation . '"');
        list($status, $text, $ms) = $this->request('POST', $endpoint, $xml, $headers);
        $this->trace[] = array('service' => $service, 'protocol' => 'SOAP', 'operation' => $operation, 'status' => $status, 'ms' => $ms);

        try {
            $parsed = soap_parse($text);
        } catch (SoapFaultException $e) {
            throw new ApiError(502, 'پاسخ SOAP سرویس ' . $service . ' نامعتبر است');
        }
        if ($parsed['name'] === 'Fault') {
            $msg = isset($parsed['fields']['faultstring']) ? $parsed['fields']['faultstring'] : 'SOAP Fault';
            throw new ApiError(422, $msg, array('service' => $service, 'faultcode' => isset($parsed['fields']['faultcode']) ? $parsed['fields']['faultcode'] : ''));
        }
        return $parsed['fields'];
    }
}
