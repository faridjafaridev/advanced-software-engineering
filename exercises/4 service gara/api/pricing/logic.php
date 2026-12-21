<?php
/**
 * api/pricing/logic.php — قوانین قیمت‌گذاری (تابع‌های خالص و قابل‌تست)
 * مالک قوانین «کد تخفیف» و «مالیات» فقط همین سرویس است.
 */
define('PRICING_TAX_RATE', 10);   // درصد؛ نرخ نمونه‌ی تمرینی

/** کدهای تخفیف: کد ← درصد و حداقل مبلغ خرید (ریال) */
function pricing_coupons()
{
    return array(
        'SAE10'   => array('percent' => 10, 'min' => 0),
        'WELCOME' => array('percent' => 5,  'min' => 0),
        'VIP20'   => array('percent' => 20, 'min' => 5000000),
    );
}

/** بررسی یک کد تخفیف نسبت به مبلغ خرید */
function pricing_validate_coupon($code, $subtotal)
{
    $code = strtoupper(trim($code));
    if ($code === '') { return array('valid' => false, 'percent' => 0, 'message' => 'کد تخفیفی وارد نشده است'); }
    $all = pricing_coupons();
    if (!isset($all[$code])) { return array('valid' => false, 'percent' => 0, 'message' => 'کد تخفیف نامعتبر است'); }
    if ($subtotal < $all[$code]['min']) {
        return array('valid' => false, 'percent' => 0, 'message' => 'این کد فقط برای خرید حداقل ' . number_format($all[$code]['min']) . ' ریال معتبر است');
    }
    return array('valid' => true, 'percent' => $all[$code]['percent'], 'message' => 'کد تخفیف اعمال شد');
}

/** محاسبه‌ی تخفیف، مالیات و مبلغ نهایی. ترتیب کلیدها باید با WSDL (CalculateTotalsResponse) یکی باشد */
function pricing_calculate_totals($subtotal, $code)
{
    $subtotal = (int)$subtotal;
    $code     = strtoupper(trim($code));
    $applied  = false; $percent = 0; $message = 'بدون کد تخفیف';
    if ($code !== '') {
        $v = pricing_validate_coupon($code, $subtotal);
        $applied = $v['valid']; $percent = $v['percent']; $message = $v['message'];
    }
    $discount = (int)round($subtotal * $percent / 100);
    $taxable  = $subtotal - $discount;
    $tax      = (int)round($taxable * PRICING_TAX_RATE / 100);
    return array(
        'subtotal' => $subtotal, 'couponCode' => $code, 'couponApplied' => $applied,
        'discountPercent' => $percent, 'discount' => $discount, 'taxable' => $taxable,
        'taxRate' => PRICING_TAX_RATE, 'tax' => $tax, 'total' => $taxable + $tax, 'message' => $message,
    );
}
