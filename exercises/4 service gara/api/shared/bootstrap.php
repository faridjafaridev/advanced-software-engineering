<?php
/** api/shared/bootstrap.php — یک فایل برای بارگذاری همه‌ی اجزای مشترک؛ هر سرویس فقط همین یک خط را require می‌کند */
require_once __DIR__ . '/config.php';
require_once __DIR__ . '/util.php';
require_once __DIR__ . '/http.php';
require_once __DIR__ . '/storage.php';
require_once __DIR__ . '/soap.php';
require_once __DIR__ . '/client.php';
require_once __DIR__ . '/registry.php';
