<?php
/**
 * ======================================================================
 *  سرویس ۲: هزینه‌ی ارسال (Shipping Service) — RESTful
 * ======================================================================
 * مالک تعرفه‌ی ارسال است. از کاتالوگ، قیمت‌گذاری و سفارش چیزی نمی‌داند.
 *
 *   GET /cities                      ← شهرهای قابل‌ارسال
 *   GET /quote?city=ساری&weight=2.5  ← هزینه و زمان تحویل
 */
require_once __DIR__ . '/../shared/bootstrap.php';
require_once __DIR__ . '/logic.php';

$router = new Router();

$router->get('/', function ($req) {
    Response::json(array('service' => 'shipping-service', 'kind' => 'REST', 'status' => 'ok',
        '_links' => array('cities' => array('href' => service_url('shipping', '/cities')))));
});

$router->get('/cities', function ($req) {
    $zones = shipping_zones();
    $items = array();
    foreach (shipping_cities() as $name => $z) {
        $items[] = array('city' => $name, 'zone' => $z, 'zone_name' => $zones[$z]['name']);
    }
    Response::json(array('count' => count($items), 'items' => $items));
});

$router->get('/quote', function ($req) {
    $city   = $req->q('city');
    $weight = $req->q('weight');
    if ($city === null || $weight === null) { throw new ApiError(422, 'پارامترهای city و weight ضروری‌اند'); }
    $w = normalize_digits($weight);
    if (!is_numeric($w)) { throw new ApiError(422, 'weight باید عدد باشد'); }
    Response::json(shipping_quote($city, (float)$w));
});

$router->run();
