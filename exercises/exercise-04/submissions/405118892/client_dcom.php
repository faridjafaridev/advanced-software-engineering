<?php
// File: client_dcom.php  -- DCOM client: the component runs on ANOTHER machine
// php.ini on the client must contain:
//   extension=com_dotnet
//   com.allow_dcom = true
// The component must be registered (regasm) on the remote server first.

$server = "SERVER-NAME-OR-IP";   // change to your remote machine

try {
    // Second argument = remote server. Syntax is identical to the local call otherwise.
    $cart = new COM("ShoppingCartCom.Cart", $server);

    $cart->AddItem("Book", 100000, 2);
    $cart->AddItem("Pen", 5000, 4);
    echo "Remote total: " . $cart->GetTotal() . "\n";             // 220000

    // With explicit credentials:
    // $cart = new COM("ShoppingCartCom.Cart", [
    //     "Server"   => $server,
    //     "Username" => "DOMAIN\\user",
    //     "Password" => "secret",
    //     "Flags"    => CLSCTX_REMOTE_SERVER,
    // ]);
} catch (com_exception $e) {
    echo "DCOM error: " . $e->getMessage() . "\n";
}
