<?php
// سرویس کاتالوگ (PHP) - ارائه اطلاعات کالا به صورت JSON
header('Content-Type: application/json; charset=utf-8');

$products = [
    1 => ['id' => 1, 'name' => 'Laptop',   'price' => 25000000],
    2 => ['id' => 2, 'name' => 'Mouse',    'price' => 350000],
    3 => ['id' => 3, 'name' => 'Keyboard', 'price' => 900000],
];

$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);

// GET /products  -> لیست همه کالاها
if ($path === '/products') {
    echo json_encode(array_values($products));
    exit;
}

// GET /products/{id} -> یک کالا
if (preg_match('#^/products/(\d+)$#', $path, $m)) {
    $id = (int)$m[1];
    if (isset($products[$id])) {
        echo json_encode($products[$id]);
    } else {
        http_response_code(404);
        echo json_encode(['error' => 'Product not found']);
    }
    exit;
}

http_response_code(404);
echo json_encode(['error' => 'Invalid endpoint']);
