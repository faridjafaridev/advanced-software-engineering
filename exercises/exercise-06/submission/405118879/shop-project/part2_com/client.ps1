# Same COM component, called from another language (PowerShell)
$calc = New-Object -ComObject Shop.PriceCalculator
"Total from PowerShell: " + $calc.Total(500000, 3, 10)
