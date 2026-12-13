<?php
// File: client.php  -- local COM client (Windows only)
// php.ini must contain: extension=com_dotnet
// Run: php client.php

try {
    $cart = new COM("ShoppingCartCom.Cart");

    $cart->AddItem("Book", 100000, 2);
    $cart->AddItem("Pen", 5000, 4);
    echo "Total (no discount): " . $cart->GetTotal() . "\n";      // 220000

    // Replace the required interface at runtime, cart code is unchanged
    $discount = new COM("ShoppingCartCom.PercentDiscount");
    $discount->Percent = 10;
    $cart->SetDiscount($discount);
    echo "Total (10% discount): " . $cart->GetTotal() . "\n";     // 198000

    // Invalid input -> the component throws -> PHP receives com_exception
    $cart->AddItem("Bad", -5, 1);
} catch (com_exception $e) {
    echo "COM error: " . $e->getMessage() . "\n";
}
