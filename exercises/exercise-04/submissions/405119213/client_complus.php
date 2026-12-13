<?php
// File: client_complus.php  - COM+ (component hosted and managed by Component Services)
// Requirement: setup_complus.vbs executed before (as Administrator)

if (!class_exists('COM')) {
    die("The COM class is not available. Use PHP on Windows and enable extension=com_dotnet.\n");
}

try {
    // 1) Read the COM+ catalog (the configuration database of Component Services)
    $catalog = new COM("COMAdmin.COMAdminCatalog");
    $apps = $catalog->GetCollection("Applications");
    $apps->Populate();

    for ($i = 0; $i < $apps->Count; $i++) {
        $app = $apps->Item($i);
        if ($app->Value("Name") !== "BankApp") {
            continue;
        }
        echo "COM+ application: " . $app->Value("Name") . "\n";
        echo "Activation (1 = Server): " . $app->Value("Activation") . "\n";

        $comps = $apps->GetCollection("Components", $app->Key);
        $comps->Populate();
        for ($j = 0; $j < $comps->Count; $j++) {
            $c = $comps->Item($j);
            echo "  Component: " . $c->Value("ProgID") . "\n";
            echo "  Transaction option (2 = Supported): " . $c->Value("Transaction") . "\n";
            echo "  Just-In-Time activation: " . ($c->Value("JustInTimeActivation") ? "yes" : "no") . "\n";
        }
    }

    // 2) Use the component: the client code is the same as plain COM,
    //    but now the object is created inside dllhost.exe under COM+ control
    $account = new COM("Bank.Account");
    $account->Deposit(250000);
    echo "Balance (via COM+): " . $account->Balance . "\n";
} catch (com_exception $e) {
    echo "Error: " . $e->getMessage() . "\n";
}
