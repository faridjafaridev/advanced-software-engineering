<?php
// File: client_dcom.php  - DCOM (component runs on another machine)
// Requirements on the client:  com.allow_dcom = true  in php.ini
// Requirements on the server:  component registered + hosted in a COM+ server
//                              application (setup_complus.vbs) + DCOM permissions (dcomcnfg)

if (!class_exists('COM')) {
    die("The COM class is not available. Use PHP on Windows and enable extension=com_dotnet.\n");
}

$server = "SERVER01";   // host name or IP address of the remote machine

try {
    // The only difference from local COM is the second argument (server name)
    $account = new COM("Bank.Account", $server);

    // To use explicit credentials instead:
    // $account = new COM("Bank.Account", [
    //     "Server"   => $server,
    //     "Username" => "DOMAIN\\user",
    //     "Password" => "secret",
    //     "Flags"    => CLSCTX_REMOTE_SERVER,
    // ]);

    $account->Owner = "Arezoo";
    $account->Deposit(1000000);
    echo "Remote balance on $server: " . $account->Balance . "\n";
} catch (com_exception $e) {
    echo "DCOM call failed: " . $e->getMessage() . "\n";
}
