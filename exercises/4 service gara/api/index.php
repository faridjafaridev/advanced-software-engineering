<?php
/**
 * api/index.php — «رجیستری سرویس‌ها» (کشف سرویس): فهرست چهار سرویس مستقل و آدرس‌هایشان
 *   GET /api/   ← صفحه‌ی وب از اینجا نقشه‌ی سرویس‌ها را می‌سازد
 */
require_once __DIR__ . '/shared/bootstrap.php';

$router = new Router();
$router->get('/', function ($req) {
    $services = array();
    foreach (services_registry() as $name => $s) {
        $entry = array('name' => $name, 'title' => $s['title'], 'kind' => $s['kind'], 'role' => $s['role'],
                       'description' => $s['description'], 'resources' => $s['resources'],
                       'baseUrl' => service_url($name, '/'));
        if (!empty($s['wsdl'])) { $entry['wsdl'] = service_url($name, '/') . '?wsdl'; }
        $services[] = $entry;
    }
    Response::json(array('app' => 'فروشگاه سرویس‌گرا', 'count' => count($services), 'services' => $services));
});
$router->run();
