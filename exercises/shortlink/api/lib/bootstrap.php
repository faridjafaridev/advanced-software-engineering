<?php
/** api/lib/bootstrap.php — بارگذاری همه‌ی اجزا با یک خط (هر نقطه‌ی ورود فقط همین را require می‌کند) */
require_once __DIR__ . '/config.php';
require_once __DIR__ . '/util.php';
require_once __DIR__ . '/http.php';
require_once __DIR__ . '/storage.php';
require_once __DIR__ . '/ratelimit.php';
require_once __DIR__ . '/auth.php';
require_once __DIR__ . '/links.php';
