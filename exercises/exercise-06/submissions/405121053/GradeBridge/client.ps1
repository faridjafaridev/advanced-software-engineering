# PowerShell client: uses the registered COM component.
$ErrorActionPreference = 'Stop'
try {
    $calc = New-Object -ComObject 'GradeBridge.Calculator'
} catch {
    Write-Host 'ERROR: Cannot create GradeBridge.Calculator. Run build.bat and register.bat (as Administrator), and use 64-bit PowerShell.'
    Write-Host $_.Exception.Message
    exit 1
}
$calc.AddCourse('Math', 3, 18)
$calc.AddCourse('Physics', 3, 14)
$calc.AddCourse('Lab', 1, 20)
$average = $calc.GetAverage().ToString('F2', [Globalization.CultureInfo]::InvariantCulture)
Write-Host "Average: $average"
Write-Host "Status: $($calc.GetStatus())"
