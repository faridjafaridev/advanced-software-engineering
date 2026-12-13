<?php
// File: client_com.php  - Local COM (same machine)
// Requirements: Windows + extension=com_dotnet in php.ini + register.bat executed

if (!class_exists('COM')) {
    die("The COM class is not available. Use PHP on Windows and enable extension=com_dotnet.\n");
}

try {
    // The client only knows the ProgID, not where or how the component is implemented
    $account = new COM("Bank.Account");

    $account->Owner = "Arezoo";
    echo "Owner: " . $account->Owner . "\n";

    $account->Deposit(500000);
    $account->Withdraw(120000);
    echo "Balance: " . $account->Balance . "\n";                  // 380000
    echo "Transactions: " . $account->TransactionCount . "\n";    // 2

    // Error handling: the component raises a COM error
    try {
        $account->Withdraw(9999999);
    } catch (com_exception $e) {
        echo "COM error: " . $e->getMessage() . "\n";
    }
} catch (com_exception $e) {
    echo "Could not create the component: " . $e->getMessage() . "\n";
}
