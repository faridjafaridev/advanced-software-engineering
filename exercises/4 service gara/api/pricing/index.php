<?php
/**
 * ======================================================================
 *  سرویس ۳: قیمت‌گذاری (Pricing Service) — SOAP + WSDL
 * ======================================================================
 * برخلاف سه سرویس دیگر که REST هستند، این سرویس با SOAP کار می‌کند و قرارداد آن در pricing.wsdl توصیف شده است.
 *
 *   GET  /api/pricing/?wsdl   ← سند WSDL (قرارداد سرویس)
 *   GET  /api/pricing/        ← معرفی سرویس (JSON)
 *   POST /api/pricing/        ← فراخوانی عملیات با پاکت SOAP (CalculateTotals ، ValidateCoupon ، GetTaxRate)
 *
 * در سبک document/literal نام عملیات = نام اولین عنصر داخل <soap:Body> است؛ بنابراین همان را می‌خوانیم و به تابع مربوط می‌فرستیم.
 */
require_once __DIR__ . '/../shared/bootstrap.php';
require_once __DIR__ . '/logic.php';

define('PRICING_NS', 'urn:sae:pricing');   // همان targetNamespace در WSDL

$method = isset($_SERVER['REQUEST_METHOD']) ? strtoupper($_SERVER['REQUEST_METHOD']) : 'GET';

if ($method === 'OPTIONS') { Response::send(204, '', 'text/plain'); }

// ---------- GET: WSDL یا معرفی سرویس ----------
if ($method === 'GET') {
    if (isset($_GET['wsdl']) || isset($_GET['WSDL'])) {
        $tpl = file_get_contents(__DIR__ . '/pricing.wsdl');
        // آدرس واقعی سرویس را در WSDL قرار می‌دهیم تا روی هر دامنه‌ای درست کار کند
        Response::send(200, str_replace('__ENDPOINT__', service_url('pricing', '/'), $tpl), 'text/xml; charset=utf-8');
    }
    Response::json(array(
        'service' => 'pricing-service', 'kind' => 'SOAP', 'status' => 'ok',
        'operations' => array('CalculateTotals', 'ValidateCoupon', 'GetTaxRate'),
        'wsdl' => service_url('pricing', '/') . '?wsdl',
    ));
}
if ($method !== 'POST') { Response::error(405, 'فقط GET و POST پشتیبانی می‌شود'); }

// ---------- POST: اجرای یک عملیات SOAP ----------
try {
    $parsed = soap_parse(file_get_contents('php://input'));
    $f      = $parsed['fields'];
    $op     = $parsed['name'];

    switch ($op) {
        case 'CalculateTotals':
            if (!isset($f['subtotal']) || !preg_match('/^\d{1,15}$/', $f['subtotal'])) {
                throw new SoapFaultException('soap:Client', 'subtotal باید عدد صحیح نامنفی باشد');
            }
            $result = pricing_calculate_totals($f['subtotal'], isset($f['couponCode']) ? $f['couponCode'] : '');
            break;

        case 'ValidateCoupon':
            if (!isset($f['couponCode']) || !isset($f['subtotal']) || !preg_match('/^\d{1,15}$/', $f['subtotal'])) {
                throw new SoapFaultException('soap:Client', 'couponCode و subtotal (عدد صحیح) ضروری‌اند');
            }
            $result = pricing_validate_coupon($f['couponCode'], (int)$f['subtotal']);
            break;

        case 'GetTaxRate':
            $result = array('taxRate' => PRICING_TAX_RATE);
            break;

        default:
            throw new SoapFaultException('soap:Client', 'عملیات ناشناخته: ' . $op);
    }
    // پاسخ: عنصری به نام <عملیات>Response (طبق WSDL)
    Response::send(200, soap_envelope_xml(PRICING_NS, $op . 'Response', $result), 'text/xml; charset=utf-8');

} catch (SoapFaultException $e) {
    // طبق SOAP 1.1 پاسخ Fault با کد HTTP 500 فرستاده می‌شود
    Response::send(500, soap_fault_xml($e->faultCode, $e->getMessage()), 'text/xml; charset=utf-8');
} catch (Throwable $e) {
    Response::send(500, soap_fault_xml('soap:Server', 'خطای داخلی سرویس'), 'text/xml; charset=utf-8');
}
