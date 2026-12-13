<?php
// فایل: index.php

require_once 'AuthService.php';
require_once 'Hashers.php';
require_once 'Repositories.php';

// حالت اول: هش bcrypt + ذخیره‌سازی در حافظه
$auth = new AuthService(new BcryptHasher(), new InMemoryUserRepository());
$auth->register("arezoo", "123456");
echo "ورود با رمز درست: " . ($auth->login("arezoo", "123456") ? "موفق" : "ناموفق") . "\n";
echo "ورود با رمز غلط: " . ($auth->login("arezoo", "abcdef") ? "موفق" : "ناموفق") . "\n";

// حالت دوم: همان مؤلفه با هش SHA-256 و ذخیره‌سازی در فایل JSON، بدون تغییر در کد AuthService
$file = __DIR__ . '/users.json';
$auth2 = new AuthService(new Sha256Hasher(), new JsonFileUserRepository($file));
if (!$auth2->userExists("ali")) {
    $auth2->register("ali", "secret99");
}
echo "ورود علی: " . ($auth2->login("ali", "secret99") ? "موفق" : "ناموفق") . "\n";

// اعتبارسنجی و تغییر رمز
try {
    $auth2->register("sara", "123");
} catch (InvalidArgumentException $e) {
    echo "خطا: " . $e->getMessage() . "\n";
}
$auth2->changePassword("ali", "secret99", "newpass77");
echo "ورود با رمز جدید: " . ($auth2->login("ali", "newpass77") ? "موفق" : "ناموفق") . "\n";
