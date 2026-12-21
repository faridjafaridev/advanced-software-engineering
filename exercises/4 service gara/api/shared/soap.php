<?php
/**
 * api/shared/soap.php — ابزارهای SOAP 1.1 (ساخت و خواندن پاکت XML) — بدون نیاز به افزونه‌ی php-soap
 * هم سرویس قیمت‌گذاری (سمت سرور) و هم سرویس سفارش (سمت کلاینت) از همین توابع استفاده می‌کنند.
 *
 * ساختار پاکت (Envelope):
 *   <soap:Envelope>
 *     <soap:Body>
 *       <tns:CalculateTotals> <tns:subtotal>…</tns:subtotal> … </tns:CalculateTotals>
 *     </soap:Body>
 *   </soap:Envelope>
 */

define('SOAP_ENV_NS', 'http://schemas.xmlsoap.org/soap/envelope/');

/** خطای SOAP؛ به یک <soap:Fault> تبدیل می‌شود */
class SoapFaultException extends Exception
{
    public $faultCode;
    public function __construct($faultCode, $message)
    {
        parent::__construct($message);
        $this->faultCode = $faultCode;
    }
}

/** ساخت پاکت SOAP با یک عنصر ریشه (نام عملیات یا نام پاسخ) و فیلدهای فرزند */
function soap_envelope_xml($namespace, $rootName, $fields)
{
    $doc  = new DOMDocument('1.0', 'UTF-8');
    $env  = $doc->createElementNS(SOAP_ENV_NS, 'soap:Envelope');
    $doc->appendChild($env);
    $body = $doc->createElementNS(SOAP_ENV_NS, 'soap:Body');
    $env->appendChild($body);
    $root = $doc->createElementNS($namespace, 'tns:' . $rootName);
    $body->appendChild($root);
    foreach ($fields as $name => $value) {
        if ($value === null) { continue; }
        if (is_bool($value)) { $value = $value ? 'true' : 'false'; }
        $el = $doc->createElementNS($namespace, 'tns:' . $name);
        $el->appendChild($doc->createTextNode((string)$value));
        $root->appendChild($el);
    }
    return $doc->saveXML();
}

/** پاکت خطا (Fault) */
function soap_fault_xml($code, $message)
{
    $doc  = new DOMDocument('1.0', 'UTF-8');
    $env  = $doc->createElementNS(SOAP_ENV_NS, 'soap:Envelope');
    $doc->appendChild($env);
    $body = $doc->createElementNS(SOAP_ENV_NS, 'soap:Body');
    $env->appendChild($body);
    $fault = $doc->createElementNS(SOAP_ENV_NS, 'soap:Fault');
    $body->appendChild($fault);
    $fault->appendChild($doc->createElement('faultcode', $code));
    $fs = $doc->createElement('faultstring');
    $fs->appendChild($doc->createTextNode($message));     // متن امن (کاراکترهای خاص XML خودکار escape می‌شوند)
    $fault->appendChild($fs);
    return $doc->saveXML();
}

/**
 * خواندن پاکت SOAP. خروجی: array('name' => نام عنصر اول Body، 'fields' => [نام فیلد => متن])
 * اگر پاکت نامعتبر باشد SoapFaultException پرتاب می‌شود.
 * (LIBXML_NONET: جلوگیری از دانلود موجودیت‌های خارجی → امنیت در برابر XXE)
 */
function soap_parse($xml)
{
    $doc  = new DOMDocument();
    $prev = libxml_use_internal_errors(true);
    $ok   = $doc->loadXML((string)$xml, LIBXML_NONET);
    libxml_clear_errors();
    libxml_use_internal_errors($prev);
    if (!$ok) { throw new SoapFaultException('soap:Client', 'XML نامعتبر است'); }

    $bodies = $doc->getElementsByTagNameNS(SOAP_ENV_NS, 'Body');
    if ($bodies->length === 0) { throw new SoapFaultException('soap:Client', 'پاکت SOAP نامعتبر است: Body پیدا نشد'); }

    $first = null;
    foreach ($bodies->item(0)->childNodes as $n) {
        if ($n->nodeType === XML_ELEMENT_NODE) { $first = $n; break; }
    }
    if ($first === null) { throw new SoapFaultException('soap:Client', 'بدنه‌ی SOAP خالی است'); }

    $fields = array();
    foreach ($first->childNodes as $c) {
        if ($c->nodeType === XML_ELEMENT_NODE) { $fields[$c->localName] = trim($c->textContent); }
    }
    return array('name' => $first->localName, 'fields' => $fields);
}
