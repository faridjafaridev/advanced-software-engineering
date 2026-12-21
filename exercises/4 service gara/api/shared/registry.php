<?php
/**
 * api/shared/registry.php — «رجیستری سرویس‌ها»: توصیف چهار سرویس مستقل (کشف سرویس)
 * صفحه‌ی وب از روی این فهرست (از طریق GET /api/) نقشه‌ی سرویس‌ها را می‌سازد.
 */
function services_registry()
{
    return array(
        'catalog' => array(
            'title' => 'سرویس کاتالوگ', 'kind' => 'REST', 'role' => 'مالک اطلاعات و موجودی کالاها',
            'description' => 'فهرست و جزئیات کالاها، جستجو و فیلتر؛ رزرو و آزادسازی موجودی برای سرویس سفارش.',
            'resources' => array('GET /products', 'GET /products/{id}', 'GET /categories', 'POST /products/{id}/reserve', 'POST /products/{id}/release'),
        ),
        'shipping' => array(
            'title' => 'سرویس هزینه‌ی ارسال', 'kind' => 'REST', 'role' => 'مالک تعرفه‌ی ارسال',
            'description' => 'محاسبه‌ی هزینه و زمان تحویل بر اساس شهر مقصد و وزن بسته.',
            'resources' => array('GET /cities', 'GET /quote?city=&weight='),
        ),
        'pricing' => array(
            'title' => 'سرویس قیمت‌گذاری', 'kind' => 'SOAP', 'role' => 'مالک قوانین تخفیف و مالیات',
            'description' => 'محاسبه‌ی تخفیف، مالیات و مبلغ نهایی؛ قرارداد سرویس با WSDL توصیف شده است.',
            'resources' => array('CalculateTotals', 'ValidateCoupon', 'GetTaxRate'),
            'wsdl' => true,
        ),
        'orders' => array(
            'title' => 'سرویس سفارش', 'kind' => 'REST', 'role' => 'هماهنگ‌کننده (Orchestrator)',
            'description' => 'سه سرویس دیگر را صدا می‌زند، سفارش را ثبت می‌کند و در صورت لغو، موجودی را برمی‌گرداند.',
            'resources' => array('POST /quotes', 'POST /', 'GET /', 'GET /{id}', 'DELETE /{id}'),
        ),
    );
}
