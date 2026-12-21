<?php
/**
 * ======================================================================
 *  سرویس ۴: سفارش (Order Service) — RESTful + هماهنگ‌کننده (Orchestrator)
 * ======================================================================
 *   POST   /quotes     ← پیش‌فاکتور (محاسبه‌ی بدون ثبت)          → 200
 *   POST   /           ← ثبت سفارش جدید                          → 201 Created + هدر Location
 *   GET    /           ← فهرست سفارش‌ها (جدیدترین اول، ?limit=)
 *   GET    /{id}       ← جزئیات یک سفارش                         → 200 یا 404
 *   DELETE /{id}       ← لغو سفارش و برگرداندن موجودی            → 200 یا 409
 *
 * بدنه‌ی ورودی POST: {"items":[{"productId":1,"quantity":2}], "city":"ساری", "coupon":"SAE10",
 *                      "customer":{"name":"…","phone":"0912…"}}
 */
require_once __DIR__ . '/../shared/bootstrap.php';
require_once __DIR__ . '/logic.php';

/** داده‌ی این سرویس: data/orders.json */
function orders_store()
{
    return new JsonStore(data_dir() . '/orders.json', array('seq' => 1000, 'orders' => array()));
}

$router = new Router();

// پیش‌فاکتور: منبع «quote» ساخته می‌شود ولی هیچ‌چیز ذخیره نمی‌شود
$router->post('/quotes', function ($req) {
    $client = new ServiceClient();
    $v = orders_validate($req->body(), false);
    $q = orders_quote($client, $v);
    $q['trace'] = $client->trace;
    Response::json($q);
});

// ثبت سفارش
$router->post('/', function ($req) {
    $client = new ServiceClient();
    $order  = orders_place($client, orders_store(), orders_validate($req->body(), true));
    $order  = orders_present($order);
    Response::json($order, 201, array('Location' => $order['_links']['self']['href']));
});

// فهرست سفارش‌ها
$router->get('/', function ($req) {
    $d     = orders_store()->read();
    $limit = max(1, min(100, (int)$req->q('limit', 20)));
    $items = array_slice($d['orders'], 0, $limit);
    Response::json(array('count' => count($items), 'items' => array_map('orders_present', $items)));
});

// جزئیات یک سفارش
$router->get('/{id}', function ($req, $params) {
    $d = orders_store()->read();
    foreach ($d['orders'] as $o) {
        if ($o['id'] === $params['id']) { Response::json(orders_present($o)); }
    }
    throw new ApiError(404, 'سفارشی با شناسه‌ی ' . $params['id'] . ' وجود ندارد');
});

// لغو سفارش: وضعیت تغییر می‌کند و موجودی کالاها به کاتالوگ برمی‌گردد
$router->delete('/{id}', function ($req, $params) {
    $found = null;
    foreach (orders_store()->read()['orders'] as $o) { if ($o['id'] === $params['id']) { $found = $o; } }
    if ($found === null) { throw new ApiError(404, 'سفارشی با شناسه‌ی ' . $params['id'] . ' وجود ندارد'); }
    if ($found['status'] !== 'confirmed') { throw new ApiError(409, 'این سفارش قبلاً لغو شده است'); }

    $client = new ServiceClient();
    orders_release($client, $found['items']);   // برگرداندن موجودی از طریق سرویس کاتالوگ

    $id = $params['id'];
    $updated = orders_store()->update(function (&$d) use ($id) {
        foreach ($d['orders'] as $i => $o) {
            if ($o['id'] === $id) {
                $d['orders'][$i]['status'] = 'cancelled';
                $d['orders'][$i]['cancelledAt'] = date('c');
                return $d['orders'][$i];
            }
        }
        return null;
    });
    Response::json(orders_present($updated));
});

$router->run();
