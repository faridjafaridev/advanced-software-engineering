<?php
/**
 * ======================================================================
 *  سرویس ۱: کاتالوگ (Catalog Service) — RESTful
 * ======================================================================
 * این سرویس «مالک» اطلاعات و موجودی کالاهاست و هیچ اطلاعی از قیمت‌گذاری، ارسال یا سفارش ندارد.
 *
 * اصول REST که اینجا رعایت شده:
 *   ۱) منبع‌محور: هر چیز یک آدرس دارد (/products ، /products/3) و با اسم (نه فعل) نام‌گذاری شده
 *   ۲) استفاده‌ی درست از روش‌های HTTP: GET برای خواندن، POST برای تغییر وضعیت
 *   ۳) کد وضعیت معنادار: 200 موفق ، 404 پیدا نشد ، 409 تعارض (موجودی کم) ، 422 ورودی نامعتبر
 *   ۴) بی‌حالتی (Stateless): هر درخواست همه‌ی اطلاعات لازم را دارد
 *   ۵) نمایش (Representation) به‌صورت JSON و پیوندهای _links به منابع مرتبط (HATEOAS ساده)
 *
 * مسیرها:  GET /products?q=&category=&sort=price|name&order=asc|desc
 *          GET /products/{id}        GET /categories
 *          POST /products/{id}/reserve   {"quantity": 2}   ← کم‌کردن موجودی (توسط سرویس سفارش)
 *          POST /products/{id}/release   {"quantity": 2}   ← برگرداندن موجودی (لغو سفارش)
 *          POST /reset                                      ← بازگرداندن موجودی اولیه (فقط برای دمو)
 */
require_once __DIR__ . '/../shared/bootstrap.php';
require_once __DIR__ . '/seed.php';

/** فروشگاه داده‌ی این سرویس (فایل data/catalog.json؛ پیش‌فرض: داده‌ی seed) */
function catalog_store()
{
    return new JsonStore(data_dir() . '/catalog.json', array('products' => catalog_seed()));
}

/** افزودن پیوندهای _links به نمایش یک کالا */
function catalog_present($p)
{
    $p['_links'] = array(
        'self'       => array('href' => service_url('catalog', '/products/' . $p['id'])),
        'collection' => array('href' => service_url('catalog', '/products')),
    );
    return $p;
}

/** پیدا کردن کالا یا خطای 404 */
function catalog_find($products, $id)
{
    foreach ($products as $p) {
        if ((int)$p['id'] === (int)$id) { return $p; }
    }
    throw new ApiError(404, 'کالایی با شناسه‌ی ' . $id . ' وجود ندارد');
}

/** خواندن و اعتبارسنجی «quantity» از بدنه‌ی درخواست */
function catalog_quantity($req)
{
    $b = $req->body();
    $q = isset($b['quantity']) ? (int)$b['quantity'] : 0;
    if ($q < 1 || $q > 1000) { throw new ApiError(422, 'quantity باید عددی بین ۱ تا ۱۰۰۰ باشد'); }
    return $q;
}

/** تغییر موجودی یک کالا (delta منفی = رزرو، مثبت = آزادسازی) — زیر قفل فایل */
function catalog_change_stock($id, $delta)
{
    return catalog_store()->update(function (&$d) use ($id, $delta) {
        foreach ($d['products'] as $i => $prod) {
            if ((int)$prod['id'] === (int)$id) {
                if ($prod['stock'] + $delta < 0) {
                    throw new ApiError(409, 'موجودی «' . $prod['name'] . '» کافی نیست (موجود: ' . $prod['stock'] . ')');
                }
                $d['products'][$i]['stock'] = $prod['stock'] + $delta;
                return $d['products'][$i];
            }
        }
        throw new ApiError(404, 'کالایی با شناسه‌ی ' . $id . ' وجود ندارد');
    });
}

$router = new Router();

// ریشه: معرفی سرویس (همچنین برای بررسی سلامت)
$router->get('/', function ($req) {
    Response::json(array(
        'service' => 'catalog-service', 'kind' => 'REST', 'status' => 'ok',
        '_links'  => array('products' => array('href' => service_url('catalog', '/products')),
                           'categories' => array('href' => service_url('catalog', '/categories'))),
    ));
});

// فهرست دسته‌ها با تعداد کالا
$router->get('/categories', function ($req) {
    $d = catalog_store()->read();
    $count = array();
    foreach ($d['products'] as $p) { $count[$p['category']] = (isset($count[$p['category']]) ? $count[$p['category']] : 0) + 1; }
    $items = array();
    foreach ($count as $name => $n) { $items[] = array('name' => $name, 'count' => $n); }
    Response::json(array('count' => count($items), 'items' => $items));
});

// فهرست کالاها با جستجو، فیلتر و مرتب‌سازی
$router->get('/products', function ($req) {
    $d = catalog_store()->read();
    $items = $d['products'];

    $q = $req->q('q');
    $cat = $req->q('category');
    if ($q !== null)   { $items = array_filter($items, function ($p) use ($q) { return str_has($p['name'] . ' ' . $p['description'], $q); }); }
    if ($cat !== null) { $items = array_filter($items, function ($p) use ($cat) { return $p['category'] === $cat; }); }
    $items = array_values($items);

    $sort  = $req->q('sort');
    $order = $req->q('order', 'asc') === 'desc' ? -1 : 1;
    if ($sort === 'price' || $sort === 'name') {
        usort($items, function ($a, $b) use ($sort, $order) {
            $x = $a[$sort]; $y = $b[$sort];
            return $order * ($x == $y ? 0 : ($x < $y ? -1 : 1));
        });
    }
    Response::json(array('count' => count($items), 'items' => array_map('catalog_present', $items)));
});

// جزئیات یک کالا
$router->get('/products/{id}', function ($req, $params) {
    $d = catalog_store()->read();
    Response::json(catalog_present(catalog_find($d['products'], $params['id'])));
});

// رزرو موجودی (تغییر وضعیت ← POST)
$router->post('/products/{id}/reserve', function ($req, $params) {
    Response::json(catalog_present(catalog_change_stock($params['id'], -catalog_quantity($req))));
});

// آزادسازی موجودی (جبران در صورت لغو یا خطا)
$router->post('/products/{id}/release', function ($req, $params) {
    Response::json(catalog_present(catalog_change_stock($params['id'], catalog_quantity($req))));
});

// بازگرداندن موجودی اولیه (برای دمو)
$router->post('/reset', function ($req) {
    catalog_store()->update(function (&$d) { $d = array('products' => catalog_seed()); return true; });
    Response::json(array('status' => 'reset'));
});

$router->run();
