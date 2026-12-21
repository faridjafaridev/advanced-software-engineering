<?php
/**
 * api/orders/logic.php — منطق سرویس سفارش (Orchestrator)
 * این سرویس خودش قیمت و تعرفه و موجودی ندارد؛ برای هر کدام سرویس مالک آن را صدا می‌زند:
 *     کاتالوگ (REST)  ←  قیمت، وزن، موجودی
 *     قیمت‌گذاری (SOAP) ←  تخفیف و مالیات
 *     ارسال (REST)    ←  هزینه‌ی ارسال
 * یعنی «ترکیب سرویس‌ها» (Service Composition / Orchestration).
 */

/** اعتبارسنجی و پاک‌سازی ورودی سفارش. $forCreate=true یعنی اطلاعات مشتری هم الزامی است */
function orders_validate($in, $forCreate)
{
    $rawItems = (isset($in['items']) && is_array($in['items'])) ? $in['items'] : array();
    if (!$rawItems) { throw new ApiError(422, 'سبد خرید خالی است'); }

    $items = array();   // productId ← quantity (ردیف‌های تکراری با هم جمع می‌شوند)
    foreach ($rawItems as $it) {
        $pid = isset($it['productId']) ? (int)$it['productId'] : 0;
        $qty = isset($it['quantity']) ? (int)$it['quantity'] : 0;
        if ($pid < 1 || $qty < 1 || $qty > 20) { throw new ApiError(422, 'ردیف سبد نامعتبر است (productId و quantity بین ۱ تا ۲۰)'); }
        $items[$pid] = (isset($items[$pid]) ? $items[$pid] : 0) + $qty;
    }

    $city = isset($in['city']) ? trim($in['city']) : '';
    if ($city === '') { throw new ApiError(422, 'شهر مقصد را انتخاب کنید'); }

    $v = array(
        'items'  => $items,
        'city'   => $city,
        'coupon' => isset($in['coupon']) ? strtoupper(trim($in['coupon'])) : '',
    );

    if ($forCreate) {
        $c     = (isset($in['customer']) && is_array($in['customer'])) ? $in['customer'] : array();
        $name  = isset($c['name']) ? trim($c['name']) : '';
        $phone = isset($c['phone']) ? preg_replace('/\s+/', '', normalize_digits($c['phone'])) : '';
        if ((function_exists('mb_strlen') ? mb_strlen($name, 'UTF-8') : strlen($name)) < 2) { throw new ApiError(422, 'نام و نام خانوادگی را وارد کنید'); }
        if (!preg_match('/^0?9\d{9}$/', $phone)) { throw new ApiError(422, 'شماره موبایل معتبر نیست (مثل 09121234567)'); }
        $v['customer'] = array('name' => $name, 'phone' => $phone);
    }
    return $v;
}

/**
 * محاسبه‌ی «پیش‌فاکتور» با صدا زدن سه سرویس دیگر. هیچ تغییری در داده‌ها نمی‌دهد (بی‌اثر، Idempotent).
 * $client = ServiceClient که تمام فراخوانی‌ها را در trace ثبت می‌کند.
 */
function orders_quote($client, $v)
{
    $lines = array(); $subtotal = 0; $weight = 0.0;

    // ۱) کاتالوگ (REST): قیمت، وزن و موجودی هر کالا
    foreach ($v['items'] as $pid => $qty) {
        $p = $client->json('catalog', 'GET /products/{id}', 'GET', service_url('catalog', '/products/' . $pid));
        if ($p['stock'] < $qty) {
            throw new ApiError(409, 'موجودی «' . $p['name'] . '» کافی نیست (موجود: ' . $p['stock'] . ')');
        }
        $lineTotal = $p['price'] * $qty;
        $lines[]   = array('productId' => $p['id'], 'name' => $p['name'], 'icon' => $p['icon'],
                           'unitPrice' => $p['price'], 'quantity' => $qty, 'lineTotal' => $lineTotal);
        $subtotal += $lineTotal;
        $weight   += $p['weight_kg'] * $qty;
    }

    // ۲) قیمت‌گذاری (SOAP): تخفیف و مالیات
    $t = $client->soap('pricing', service_url('pricing', '/'), 'urn:sae:pricing', 'CalculateTotals',
                       array('subtotal' => $subtotal, 'couponCode' => $v['coupon']));
    if ($v['coupon'] !== '' && $t['couponApplied'] !== 'true') { throw new ApiError(422, $t['message']); }

    // ۳) ارسال (REST): هزینه و زمان تحویل
    $query = 'city=' . rawurlencode($v['city']) . '&weight=' . number_format($weight, 3, '.', '');
    $s = $client->json('shipping', 'GET /quote', 'GET', service_url('shipping', '/quote?' . $query));

    $shipping = (int)$s['cost'];
    return array(
        'lines'           => $lines,
        'subtotal'        => (int)$t['subtotal'],
        'coupon'          => $v['coupon'],
        'discountPercent' => (int)$t['discountPercent'],
        'discount'        => (int)$t['discount'],
        'taxable'         => (int)$t['taxable'],
        'taxRate'         => (int)$t['taxRate'],
        'tax'             => (int)$t['tax'],
        'shipping'        => $shipping,
        'grandTotal'      => (int)$t['total'] + $shipping,
        'deliveryTime'    => $s['delivery_time'],
        'zone'            => $s['zone_name'],
        'weightKg'        => round($weight, 3),
    );
}

/** آزادسازی موجودی چند ردیف (جبران). خطای هر ردیف نادیده گرفته می‌شود تا بقیه آزاد شوند */
function orders_release($client, $items)
{
    foreach ($items as $pid => $qty) {
        try {
            $client->json('catalog', 'POST /products/{id}/release', 'POST', service_url('catalog', '/products/' . $pid . '/release'), array('quantity' => $qty));
        } catch (ApiError $e) { /* ادامه می‌دهیم */ }
    }
}

/** ثبت سفارش: پیش‌فاکتور ← رزرو موجودی ← ذخیره. اگر وسط کار خطا شد، موجودیِ رزروشده برگردانده می‌شود (جبران) */
function orders_place($client, $store, $v)
{
    $q = orders_quote($client, $v);

    $reserved = array();
    try {
        foreach ($v['items'] as $pid => $qty) {
            $client->json('catalog', 'POST /products/{id}/reserve', 'POST', service_url('catalog', '/products/' . $pid . '/reserve'), array('quantity' => $qty));
            $reserved[$pid] = $qty;
        }
    } catch (ApiError $e) {
        orders_release($client, $reserved);   // جبران: ردیف‌هایی که قبلاً رزرو شده بودند آزاد می‌شوند
        throw $e;
    }

    $trace = $client->trace;
    return $store->update(function (&$d) use ($q, $v, $trace) {
        $d['seq'] = $d['seq'] + 1;
        $order = array_merge(array(
            'id' => 'ORD-' . $d['seq'], 'status' => 'confirmed', 'createdAt' => date('c'),
            'customer' => $v['customer'], 'city' => $v['city'],
            'items' => $v['items'],
        ), $q, array('trace' => $trace));
        array_unshift($d['orders'], $order);              // جدیدترین اول
        $d['orders'] = array_slice($d['orders'], 0, 100); // حداکثر ۱۰۰ سفارش نگه‌داری می‌شود
        return $order;
    });
}

/** افزودن پیوندهای _links به نمایش سفارش */
function orders_present($o)
{
    $o['_links'] = array('self' => array('href' => service_url('orders', '/' . $o['id'])),
                         'collection' => array('href' => service_url('orders', '/')));
    return $o;
}
