# ساخت نمونه از مولفه COM صرفا با استفاده از ProgID ثبت‌شده در سیستم‌عامل

$comObject = New-Object -ComObject "UniversityLab.CurrencyConverter"

Write-Output $comObject.GetComponentInfo()
$result = $comObject.ConvertUsdToIrr(150)
Write-Output "150 USD equals: $result IRR"