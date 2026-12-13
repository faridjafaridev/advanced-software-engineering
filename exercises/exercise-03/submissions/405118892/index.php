<?php
// فایل: index.php

require_once 'ShoppingCart.php';
require_once 'Discounts.php';

// بدون تخفیف
$cart = new ShoppingCart(new NoDiscount());
$cart->addItem("کتاب", 100000, 2);
$cart->addItem("خودکار", 5000, 4);
echo "جمع کل: " . $cart->getTotal() . "\n";   // 220000

// همان مؤلفه با تخفیف ۱۰ درصد، بدون تغییر در کد سبد خرید
$cart2 = new ShoppingCart(new PercentDiscount(10));
$cart2->addItem("کتاب", 100000, 2);
echo "جمع با تخفیف: " . $cart2->getTotal() . "\n";  // 180000