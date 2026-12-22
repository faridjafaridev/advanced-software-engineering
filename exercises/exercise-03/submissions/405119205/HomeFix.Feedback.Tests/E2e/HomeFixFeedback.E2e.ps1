#!/usr/bin/env pwsh
<#
.SYNOPSIS
    HomeFix Feedback Service — Real Cross-Language End-to-End Test

.DESCRIPTION
    Starts the three Exercise 02 Python services and the Exercise 03 C# API,
    then executes ten real HTTP scenarios. All databases and process logs are
    isolated under a unique temporary directory.

.PARAMETER Exercise02Root
    Optional path to the Exercise 02 submission directory containing:
    identity_service, booking_management, and service_catalog.

.NOTES
    Requires PowerShell 7.4+, .NET 10 SDK/runtime, Python 3, Git, and tar.
#>
[CmdletBinding()]
param(
    [string]$Exercise02Root
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3.0

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
$ScriptDir = $PSScriptRoot
$ProjectRoot = (Resolve-Path (Join-Path $ScriptDir '..\..')).Path
$SolutionFile = Join-Path $ProjectRoot 'HomeFix.Feedback.sln'
$ApiProject = Join-Path $ProjectRoot 'HomeFix.Feedback.Api\HomeFix.Feedback.Api.csproj'
$ApiWorkingDirectory = Join-Path $ProjectRoot 'HomeFix.Feedback.Api'

$E2E_ROOT = Join-Path $env:TEMP ("homefix-e2e-" + [guid]::NewGuid().ToString('N'))
$PYTHON_ROOT = Join-Path $E2E_ROOT 'python-services'
$CSHARP_DB = Join-Path $E2E_ROOT 'feedback.db'
$PROCESS_LOG_ROOT = Join-Path $E2E_ROOT 'process-logs'
New-Item -ItemType Directory -Path $E2E_ROOT, $PROCESS_LOG_ROOT -Force | Out-Null

# Allocate four independent loopback ports instead of assuming 5001-5004 are free.
# This avoids collisions with leftovers from earlier runs and unrelated local apps.
function Get-FreeTcpPort {
    $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 0)
    try {
        $listener.Start()
        return [int]$listener.LocalEndpoint.Port
    }
    finally {
        $listener.Stop()
    }
}

$allocatedPorts = @()
while ($allocatedPorts.Count -lt 4) {
    $candidatePort = Get-FreeTcpPort
    if ($candidatePort -notin $allocatedPorts) {
        $allocatedPorts += $candidatePort
    }
}

$PORT_CATALOG = [int]$allocatedPorts[0]
$PORT_BOOKING = [int]$allocatedPorts[1]
$PORT_IDENTITY = [int]$allocatedPorts[2]
$PORT_CS = [int]$allocatedPorts[3]

$BASE_CATALOG = "http://127.0.0.1:$PORT_CATALOG"
$BASE_BOOKING = "http://127.0.0.1:$PORT_BOOKING"
$BASE_IDENTITY = "http://127.0.0.1:$PORT_IDENTITY"
$BASE_CS = "http://127.0.0.1:$PORT_CS"

$JWT_SECRET_KEY = 'homefix-e2e-jwt-secret-key-32-bytes-long!!'
$ADMIN_REG_KEY = 'homefix-e2e-admin-key'
$PROVIDER_REG_KEY = 'homefix-e2e-provider-key'

$script:Processes = @()
$script:CleanupDone = $false
$script:E2E_FAILED = $false
$script:LOG_FILE = Join-Path $E2E_ROOT 'e2e.log'

# ---------------------------------------------------------------------------
# Logging and process management
# ---------------------------------------------------------------------------
function Write-Log {
    param([string]$Message)

    $timestamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss.fff'
    $line = "[$timestamp] $Message"
    Write-Host $line
    Add-Content -LiteralPath $script:LOG_FILE -Value $line -ErrorAction SilentlyContinue
}

function Write-ProcessOutput {
    param([object]$ProcessRecord, [int]$Tail = 40)

    foreach ($stream in @(
        [pscustomobject]@{ Name = 'STDOUT'; Path = $ProcessRecord.StdOutPath },
        [pscustomobject]@{ Name = 'STDERR'; Path = $ProcessRecord.StdErrPath }
    )) {
        if (-not (Test-Path -LiteralPath $stream.Path)) {
            continue
        }

        $lines = @(Get-Content -LiteralPath $stream.Path -Tail $Tail -ErrorAction SilentlyContinue)
        if ($lines.Count -eq 0) {
            continue
        }

        Write-Log "----- $($ProcessRecord.Name) PID $($ProcessRecord.Process.Id) $($stream.Name), last $Tail lines -----"
        foreach ($line in $lines) {
            Write-Log "[$($ProcessRecord.Name) $($stream.Name)] $line"
        }
    }
}

function Start-ProcessAndTrack {
    param(
        [Parameter(Mandatory)][string]$Name,
        [Parameter(Mandatory)][string]$FilePath,
        [Parameter(Mandatory)][string]$Arguments,
        [Parameter(Mandatory)][string]$WorkingDirectory,
        [hashtable]$Environment = @{}
    )

    $safeName = ($Name -replace '[^a-zA-Z0-9_-]', '_')
    $stdoutPath = Join-Path $PROCESS_LOG_ROOT "$safeName.stdout.log"
    $stderrPath = Join-Path $PROCESS_LOG_ROOT "$safeName.stderr.log"
    $processEnvironment = @{}

    foreach ($key in $Environment.Keys) {
        if ($null -ne $Environment[$key]) {
            $processEnvironment[$key] = [string]$Environment[$key]
        }
    }

    $startParams = @{
        FilePath               = $FilePath
        ArgumentList           = $Arguments
        WorkingDirectory       = $WorkingDirectory
        PassThru               = $true
        NoNewWindow            = $true
        RedirectStandardOutput = $stdoutPath
        RedirectStandardError  = $stderrPath
        ErrorAction            = 'Stop'
    }

    if ($processEnvironment.Count -gt 0) {
        $startParams.Environment = $processEnvironment
    }

    $process = Start-Process @startParams
    $record = [pscustomobject]@{
        Name       = $Name
        Process    = $process
        StdOutPath = $stdoutPath
        StdErrPath = $stderrPath
    }

    $script:Processes += $record
    Write-Log "Started $Name PID $($process.Id): $FilePath $Arguments (cwd=$WorkingDirectory)"
    return $record
}

function Stop-AllProcesses {
    if ($script:CleanupDone) {
        return
    }

    $script:CleanupDone = $true
    Write-Log 'Stopping tracked child processes...'

    foreach ($record in $script:Processes) {
        $process = $record.Process
        try {
            if (-not $process.HasExited) {
                $process.Kill()
                $null = $process.WaitForExit(10000)
            }
        }
        catch {
            Write-Log "Warning: could not stop $($record.Name) PID $($process.Id): $_"
        }
    }

    foreach ($record in $script:Processes) {
        try {
            if (-not $record.Process.HasExited) {
                Write-Log "Warning: $($record.Name) PID $($record.Process.Id) is still running after cleanup."
            }
        }
        catch {}

        Write-ProcessOutput -ProcessRecord $record -Tail 40
        try { $record.Process.Dispose() } catch {}
    }

    $script:Processes = @()
}

# ---------------------------------------------------------------------------
# HTTP, health, and assertion helpers
# ---------------------------------------------------------------------------
function Invoke-JsonRequest {
    param(
        [Parameter(Mandatory)][string]$Uri,
        [Parameter(Mandatory)][ValidateSet('GET', 'POST', 'PATCH', 'PUT', 'DELETE')][string]$Method,
        [object]$Body = $null,
        [hashtable]$Headers = @{},
        [int]$TimeoutSec = 15
    )

    $requestParams = @{
        Uri               = $Uri
        Method            = $Method
        TimeoutSec        = $TimeoutSec
        SkipHttpErrorCheck = $true
        StatusCodeVariable = 'responseStatusCode'
        ErrorAction       = 'Stop'
    }

    if ($null -ne $Body) {
        $requestParams.ContentType = 'application/json'
        if ($Body -is [string]) {
            $requestParams.Body = $Body
        }
        else {
            $requestParams.Body = $Body | ConvertTo-Json -Depth 20 -Compress
        }
    }

    if ($Headers.Count -gt 0) {
        $requestParams.Headers = $Headers
    }

    $responseBody = Invoke-RestMethod @requestParams
    return [pscustomobject]@{
        StatusCode = [int]$responseStatusCode
        Body       = $responseBody
    }
}

function Wait-Health {
    param(
        [Parameter(Mandatory)][string]$BaseUrl,
        [Parameter(Mandatory)][string]$Name,
        [int]$TimeoutSeconds = 60,
        [string]$ProbePath = '/health',
        [object]$ProcessRecord = $null
    )

    $probeUrl = "$($BaseUrl.TrimEnd('/'))$ProbePath"
    Write-Log "Waiting for $Name at $probeUrl ..."
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)

    while ((Get-Date) -lt $deadline) {
        if ($null -ne $ProcessRecord -and $ProcessRecord.Process.HasExited) {
            Write-ProcessOutput -ProcessRecord $ProcessRecord -Tail 100
            throw "$Name process exited before becoming ready (exit code $($ProcessRecord.Process.ExitCode))."
        }

        try {
            $response = Invoke-RestMethod -Uri $probeUrl -Method Get -TimeoutSec 5 -ErrorAction Stop
            $isReady = $false

            if ($ProbePath -eq '/openapi/v1.json') {
                $isReady = $null -ne $response -and $null -ne $response.paths
            }
            else {
                $isReady = $null -ne $response -and $response.status -eq 'OK'
            }

            if ($isReady) {
                Write-Log "$Name is ready."
                return
            }
        }
        catch {
            # Keep polling until the process is ready or the timeout expires.
        }

        Start-Sleep -Milliseconds 750
    }

    if ($null -ne $ProcessRecord) {
        Write-ProcessOutput -ProcessRecord $ProcessRecord -Tail 100
    }

    throw "$Name did not become ready within $TimeoutSeconds seconds. See process stdout/stderr above."
}

function Assert-Status {
    param([int]$Expected, [int]$Actual, [string]$Scenario, [string]$TestName)

    if ($Expected -ne $Actual) {
        $script:E2E_FAILED = $true
        Write-Log "FAIL [$Scenario] $TestName`: expected HTTP $Expected, got HTTP $Actual"
    }
    else {
        Write-Log "PASS [$Scenario] $TestName`: HTTP $Actual"
    }
}

function Assert-True {
    param([bool]$Condition, [string]$Scenario, [string]$TestName, [string]$Message = '')

    if (-not $Condition) {
        $script:E2E_FAILED = $true
        Write-Log "FAIL [$Scenario] $TestName`: $Message"
    }
    else {
        Write-Log "PASS [$Scenario] $TestName"
    }
}

function New-GuidEmail {
    param([string]$Prefix = 'cust')
    return "$Prefix-$([guid]::NewGuid().ToString('N'))@example.test"
}

function Invoke-SqliteScalar {
    param([Parameter(Mandatory)][string]$DbPath, [Parameter(Mandatory)][string]$Query)

    $pythonCode = @'
import sqlite3, sys
connection = sqlite3.connect(sys.argv[1])
try:
    cursor = connection.cursor()
    cursor.execute(sys.argv[2])
    row = cursor.fetchone()
    print(row[0] if row else '')
finally:
    connection.close()
'@

    $output = & python -c $pythonCode $DbPath $Query 2>&1
    $pythonExitCode = $LASTEXITCODE
    if ($pythonExitCode -ne 0) {
        throw "SQLite verification failed: $($output -join [Environment]::NewLine)"
    }

    return [int](($output | Select-Object -Last 1).ToString().Trim())
}

function Get-ServiceStats {
    param([Parameter(Mandatory)][string]$ServiceName, [int]$Page = 1, [int]$PageSize = 100)

    $encodedName = [System.Uri]::EscapeDataString($ServiceName)
    $uri = "$BASE_CS/api/feedback/services?serviceName=$encodedName&page=$Page&pageSize=$PageSize"
    $response = Invoke-JsonRequest -Uri $uri -Method GET

    if ($response.StatusCode -ne 200) {
        throw "Public service statistics request failed with HTTP $($response.StatusCode)."
    }

    return $response.Body
}

# ---------------------------------------------------------------------------
# Scenario setup helpers
# ---------------------------------------------------------------------------
function New-TestCustomer {
    param([string]$NamePrefix = 'cust', [string]$Password = 'Password123!')

    $email = New-GuidEmail -Prefix $NamePrefix
    $phone = '09{0:D9}' -f (Get-Random -Minimum 0 -Maximum 1000000000)

    $registration = Invoke-JsonRequest `
        -Uri "$BASE_IDENTITY/auth/register" `
        -Method POST `
        -Body @{ full_name = "Test Customer $NamePrefix"; email = $email; phone = $phone; password = $Password }

    if ($registration.StatusCode -lt 200 -or $registration.StatusCode -ge 300) {
        throw "Customer registration failed (HTTP $($registration.StatusCode)): $($registration.Body | ConvertTo-Json -Depth 10 -Compress)"
    }

    $login = Invoke-JsonRequest `
        -Uri "$BASE_IDENTITY/auth/login" `
        -Method POST `
        -Body @{ email = $email; password = $Password }

    if ($login.StatusCode -ne 200 -or [string]::IsNullOrWhiteSpace([string]$login.Body.access_token)) {
        throw "Customer login failed (HTTP $($login.StatusCode))."
    }

    return @{
        Email    = $email
        Phone    = $phone
        Password = $Password
        Token    = [string]$login.Body.access_token
        Role     = [string]$login.Body.role
        Account  = $registration.Body
    }
}

function New-TestAdmin {
    $email = New-GuidEmail -Prefix 'admin'

    $registration = Invoke-JsonRequest `
        -Uri "$BASE_IDENTITY/auth/admin/register" `
        -Method POST `
        -Headers @{ 'X-Admin-Registration-Key' = $ADMIN_REG_KEY } `
        -Body @{ full_name = 'Test Admin'; email = $email; password = 'Password123!' }

    if ($registration.StatusCode -lt 200 -or $registration.StatusCode -ge 300) {
        throw "Admin registration failed (HTTP $($registration.StatusCode)): $($registration.Body | ConvertTo-Json -Depth 10 -Compress)"
    }

    $login = Invoke-JsonRequest `
        -Uri "$BASE_IDENTITY/auth/login" `
        -Method POST `
        -Body @{ email = $email; password = 'Password123!' }

    if ($login.StatusCode -ne 200 -or [string]::IsNullOrWhiteSpace([string]$login.Body.access_token)) {
        throw "Admin login failed (HTTP $($login.StatusCode))."
    }

    return @{ Email = $email; Token = [string]$login.Body.access_token; Role = [string]$login.Body.role }
}

function New-TestProvider {
    $email = New-GuidEmail -Prefix 'provider'

    $registration = Invoke-JsonRequest `
        -Uri "$BASE_IDENTITY/auth/provider/register" `
        -Method POST `
        -Headers @{ 'X-Provider-Registration-Key' = $PROVIDER_REG_KEY } `
        -Body @{ full_name = 'Test Provider'; email = $email; password = 'Password123!' }

    if ($registration.StatusCode -lt 200 -or $registration.StatusCode -ge 300) {
        throw "Provider registration failed (HTTP $($registration.StatusCode)): $($registration.Body | ConvertTo-Json -Depth 10 -Compress)"
    }

    $login = Invoke-JsonRequest `
        -Uri "$BASE_IDENTITY/auth/login" `
        -Method POST `
        -Body @{ email = $email; password = 'Password123!' }

    if ($login.StatusCode -ne 200 -or [string]::IsNullOrWhiteSpace([string]$login.Body.access_token)) {
        throw "Provider login failed (HTTP $($login.StatusCode))."
    }

    return @{ Email = $email; Token = [string]$login.Body.access_token; Role = [string]$login.Body.role }
}

function Get-FuturePreferredDate {
    param([ValidateRange(1, 365)][int]$DaysAhead = 7)

    # Exercise 02 validates that preferred_date contains an explicit UTC offset
    # or timezone designator. DateTimeOffset preserves the machine's local offset.
    return [DateTimeOffset]::Now.AddDays($DaysAhead).ToString(
        "yyyy-MM-dd'T'HH:mm:sszzz",
        [System.Globalization.CultureInfo]::InvariantCulture
    )
}

function Get-TestService {
    $response = Invoke-JsonRequest -Uri "$BASE_CATALOG/services" -Method GET
    if ($response.StatusCode -ne 200) {
        throw "Service Catalog request failed with HTTP $($response.StatusCode)."
    }

    # The catalog endpoint returns an envelope: { "services": [...] }.
    $services = @($response.Body.services)
    $service = $services | Where-Object { $_.is_available -eq $true } | Select-Object -First 1

    if ($null -eq $service) {
        throw "No available services found. Catalog response: $($response.Body | ConvertTo-Json -Depth 10 -Compress)"
    }

    return $service
}

function Get-UtcDateTimeTicks {
    param([Parameter(Mandatory)][object]$Value)

    # Invoke-RestMethod may materialize ISO-8601 JSON values as DateTime.
    # Casting DateTime to string uses the current culture and drops fractional
    # seconds, which made distinct bookings created within one second collide.
    if ($Value -is [DateTimeOffset]) {
        return [long]$Value.UtcDateTime.Ticks
    }

    if ($Value -is [DateTime]) {
        $dateTime = [DateTime]$Value
        if ($dateTime.Kind -eq [DateTimeKind]::Unspecified) {
            # The Booking API serializes these fields as UTC (with a trailing Z).
            $dateTime = [DateTime]::SpecifyKind($dateTime, [DateTimeKind]::Utc)
        }
        else {
            $dateTime = $dateTime.ToUniversalTime()
        }
        return [long]$dateTime.Ticks
    }

    $text = [string]$Value
    $parsed = [DateTimeOffset]::MinValue
    $styles = [System.Globalization.DateTimeStyles]::AssumeUniversal -bor
        [System.Globalization.DateTimeStyles]::AdjustToUniversal

    $success = [DateTimeOffset]::TryParse(
        $text,
        [System.Globalization.CultureInfo]::InvariantCulture,
        $styles,
        [ref]$parsed
    )

    if (-not $success) {
        throw "Could not parse UTC timestamp '$text'."
    }

    return [long]$parsed.UtcDateTime.Ticks
}

function Get-AdminBookingRecordForCreatedBooking {
    param(
        [Parameter(Mandatory)][string]$AdminToken,
        [Parameter(Mandatory)][object]$CreatedBooking
    )

    # Exercise 02 deliberately omits booking_code from AdminBookingSchema.
    # Both create and admin-list responses expose the same UTC timestamps.
    # Compare their full UTC ticks, not culture-formatted strings: PowerShell's
    # default DateTime string representation drops sub-second precision.
    $createdAtValue = $CreatedBooking.created_at
    $preferredDateValue = $CreatedBooking.preferred_date
    $serviceName = [string]$CreatedBooking.service_name
    $estimatedPrice = [int]$CreatedBooking.estimated_price

    if ($null -eq $createdAtValue -or
        $null -eq $preferredDateValue -or
        [string]::IsNullOrWhiteSpace($serviceName)) {
        throw "Booking creation response is missing fields required to locate it in the admin list: $($CreatedBooking | ConvertTo-Json -Depth 10 -Compress)"
    }

    $createdAtTicks = Get-UtcDateTimeTicks -Value $createdAtValue
    $preferredDateTicks = Get-UtcDateTimeTicks -Value $preferredDateValue

    $adminList = Invoke-JsonRequest `
        -Uri "$BASE_BOOKING/admin/repair-requests" `
        -Method GET `
        -Headers @{ Authorization = "Bearer $AdminToken" }

    if ($adminList.StatusCode -ne 200) {
        throw "Admin booking list failed (HTTP $($adminList.StatusCode)): $($adminList.Body | ConvertTo-Json -Depth 10 -Compress)"
    }

    $bookings = @($adminList.Body.bookings)
    $matches = @($bookings | Where-Object {
        (Get-UtcDateTimeTicks -Value $_.created_at) -eq $createdAtTicks -and
        (Get-UtcDateTimeTicks -Value $_.preferred_date) -eq $preferredDateTicks -and
        [string]$_.service_name -ceq $serviceName -and
        [int]$_.estimated_price -eq $estimatedPrice
    })

    if ($matches.Count -ne 1) {
        $visibleCandidates = @($bookings | Select-Object -First 8 | ForEach-Object {
            [pscustomobject]@{
                id = $_.id
                service_name = $_.service_name
                preferred_date = $_.preferred_date
                created_at = $_.created_at
                created_at_utc_ticks = Get-UtcDateTimeTicks -Value $_.created_at
                estimated_price = $_.estimated_price
                status = $_.status
            }
        })

        $createdAtDisplay = if ($createdAtValue -is [DateTime] -or $createdAtValue -is [DateTimeOffset]) {
            $createdAtValue.ToString('o', [System.Globalization.CultureInfo]::InvariantCulture)
        }
        else {
            [string]$createdAtValue
        }

        throw "Expected exactly one admin booking matching full-precision created_at '$createdAtDisplay' (UTC ticks $createdAtTicks), service '$serviceName', preferred_date UTC ticks $preferredDateTicks, and price $estimatedPrice; found $($matches.Count). Recent admin records: $($visibleCandidates | ConvertTo-Json -Depth 10 -Compress)"
    }

    if ($null -eq $matches[0].id -or [int]$matches[0].id -le 0) {
        throw "Matched admin booking does not contain a valid numeric id: $($matches[0] | ConvertTo-Json -Depth 10 -Compress)"
    }

    return $matches[0]
}

function Complete-BookingLifecycle {
    param(
        [Parameter(Mandatory)][string]$CustomerToken,
        [Parameter(Mandatory)][object]$Service
    )

    $create = Invoke-JsonRequest `
        -Uri "$BASE_BOOKING/repair-requests" `
        -Method POST `
        -Headers @{ Authorization = "Bearer $CustomerToken" } `
        -Body @{
            service_id = $Service.id
            address = '123 Test Street, Test City'
            problem_description = 'Test repair problem description'
            preferred_date = (Get-FuturePreferredDate)
        }

    if ($create.StatusCode -lt 200 -or $create.StatusCode -ge 300) {
        throw "Booking creation failed (HTTP $($create.StatusCode)): $($create.Body | ConvertTo-Json -Depth 10 -Compress)"
    }

    $bookingCode = [string]$create.Body.booking_code
    if ([string]::IsNullOrWhiteSpace($bookingCode)) {
        throw "Booking creation response did not contain booking_code."
    }

    Write-Log "  Created booking: $bookingCode (status=$($create.Body.status), payment=$($create.Body.payment_status))"

    $admin = New-TestAdmin
    $bookingRecord = Get-AdminBookingRecordForCreatedBooking `
        -AdminToken $admin.Token `
        -CreatedBooking $create.Body

    $bookingId = [int]$bookingRecord.id
    Write-Log "  Resolved admin booking id: $bookingId (booking_code is intentionally hidden from admin list)"
    $confirm = Invoke-JsonRequest `
        -Uri "$BASE_BOOKING/admin/repair-requests/$bookingId/status" `
        -Method PATCH `
        -Headers @{ Authorization = "Bearer $($admin.Token)" } `
        -Body @{ status = 'CONFIRMED' }

    if ($confirm.StatusCode -lt 200 -or $confirm.StatusCode -ge 300) {
        throw "Booking confirmation failed (HTTP $($confirm.StatusCode)): $($confirm.Body | ConvertTo-Json -Depth 10 -Compress)"
    }

    $payment = Invoke-JsonRequest `
        -Uri "$BASE_BOOKING/repair-requests/$bookingCode/pay" `
        -Method POST `
        -Headers @{ Authorization = "Bearer $CustomerToken" }

    if ($payment.StatusCode -lt 200 -or $payment.StatusCode -ge 300) {
        throw "Booking payment failed (HTTP $($payment.StatusCode)): $($payment.Body | ConvertTo-Json -Depth 10 -Compress)"
    }
    Write-Log "  Payment: $($payment.Body.payment_status)"

    $completion = Invoke-JsonRequest `
        -Uri "$BASE_BOOKING/repair-requests/$bookingCode/complete" `
        -Method POST `
        -Headers @{ Authorization = "Bearer $CustomerToken" }

    if ($completion.StatusCode -lt 200 -or $completion.StatusCode -ge 300) {
        throw "Booking completion failed (HTTP $($completion.StatusCode)): $($completion.Body | ConvertTo-Json -Depth 10 -Compress)"
    }

    Write-Log "  Completion: $($completion.Body.status)"
    if ($completion.Body.status -ne 'COMPLETED') {
        throw "Booking $bookingCode did not reach COMPLETED status."
    }

    return @{ BookingCode = $bookingCode; CustomerToken = $CustomerToken }
}

function Submit-Feedback {
    param(
        [Parameter(Mandatory)][string]$Token,
        [Parameter(Mandatory)][string]$BookingCode,
        [Parameter(Mandatory)][int]$Rating,
        [string]$Comment = ''
    )

    $body = @{ bookingCode = $BookingCode; rating = $Rating }
    if (-not [string]::IsNullOrEmpty($Comment)) {
        $body.comment = $Comment
    }

    return Invoke-JsonRequest `
        -Uri "$BASE_CS/api/feedback" `
        -Method POST `
        -Headers @{ Authorization = "Bearer $Token" } `
        -Body $body
}

# ---------------------------------------------------------------------------
# Main E2E workflow
# ---------------------------------------------------------------------------
try {
    Write-Log '=== HomeFix Feedback Service — Real Cross-Language E2E Test ==='
    Write-Log "Project root: $ProjectRoot"
    Write-Log "E2E temp root: $E2E_ROOT"
    Write-Log ".NET SDK: $(dotnet --version)"
    Write-Log "Python: $(python --version 2>&1)"
    Write-Log "PowerShell: $($PSVersionTable.PSVersion)"
    Write-Log "Allocated ports: Catalog=$PORT_CATALOG, Booking=$PORT_BOOKING, Identity=$PORT_IDENTITY, CSharp=$PORT_CS"

    if ($PSVersionTable.PSVersion -lt [version]'7.4') {
        throw 'PowerShell 7.4 or newer is required (the script uses Start-Process -Environment).'
    }
    if (-not (Test-Path -LiteralPath $SolutionFile)) {
        throw "Solution file not found: $SolutionFile"
    }
    if (-not (Test-Path -LiteralPath $ApiProject)) {
        throw "API project not found: $ApiProject"
    }

    # Verify the just-allocated ports are still free. In the unlikely event another
    # process claimed one between allocation and startup, fail without killing it.
    $requiredPorts = @($PORT_CATALOG, $PORT_BOOKING, $PORT_IDENTITY, $PORT_CS)
    $listening = @(Get-NetTCPConnection -State Listen -LocalPort $requiredPorts -ErrorAction SilentlyContinue)
    if ($listening.Count -gt 0) {
        $portOwners = $listening | ForEach-Object {
            "port $($_.LocalPort) (PID $($_.OwningProcess))"
        }
        throw "A dynamically allocated E2E port was claimed before startup: $($portOwners -join ', '). Rerun the script; no processes were stopped."
    }

    # Step 1: Obtain Exercise 02 sources.
    Write-Log "`n=== Step 1: Obtain Exercise 02 Python sources ==="

    if (-not [string]::IsNullOrWhiteSpace($Exercise02Root)) {
        $resolvedExercise02 = (Resolve-Path -LiteralPath $Exercise02Root).Path
        $candidateRoot = $resolvedExercise02
        if (-not (Test-Path (Join-Path $candidateRoot 'identity_service'))) {
            $nestedCandidate = Join-Path $candidateRoot 'submissions\405119205'
            if (Test-Path (Join-Path $nestedCandidate 'identity_service')) {
                $candidateRoot = $nestedCandidate
            }
        }
        $PYTHON_SRC_ROOT = $candidateRoot
        Write-Log "Using Exercise 02 source directory: $PYTHON_SRC_ROOT"
    }
    else {
        $repoRootOutput = & git -C $ProjectRoot rev-parse --show-toplevel 2>&1
        if ($LASTEXITCODE -ne 0) {
            throw "Could not locate Git repository from $ProjectRoot`: $($repoRootOutput -join ' ')"
        }
        $repoRoot = ($repoRootOutput | Select-Object -Last 1).ToString().Trim()
        $archiveRoot = Join-Path $E2E_ROOT 'git-archive'
        $archiveFile = Join-Path $E2E_ROOT 'exercise-02.tar'
        New-Item -ItemType Directory -Path $archiveRoot -Force | Out-Null

        Write-Log "Extracting Exercise 02 branch from repository: $repoRoot"
        $archiveOutput = & git -C $repoRoot archive --format=tar --output=$archiveFile exercise-02 2>&1
        if ($LASTEXITCODE -ne 0) {
            throw "git archive failed. Confirm that branch 'exercise-02' exists. $($archiveOutput -join ' ')"
        }
        if (-not (Test-Path -LiteralPath $archiveFile)) {
            throw 'Git archive command succeeded but did not create its tar file.'
        }

        $tarOutput = & tar -xf $archiveFile -C $archiveRoot 2>&1
        if ($LASTEXITCODE -ne 0) {
            throw "Could not extract Exercise 02 archive: $($tarOutput -join ' ')"
        }

        $directCandidate = Join-Path $archiveRoot 'exercises\exercise-02\submissions\405119205'
        if (Test-Path (Join-Path $directCandidate 'identity_service')) {
            $PYTHON_SRC_ROOT = $directCandidate
        }
        else {
            $candidates = @(Get-ChildItem -Path $archiveRoot -Filter 'identity_service' -Directory -Recurse |
                ForEach-Object { $_.Parent.FullName })
            if ($candidates.Count -eq 0) {
                throw 'Could not locate identity_service in the Exercise 02 archive.'
            }
            $PYTHON_SRC_ROOT = $candidates[0]
        }

        Write-Log "Extracted Exercise 02 source to: $PYTHON_SRC_ROOT"
    }

    foreach ($serviceDirectory in @('identity_service', 'booking_management', 'service_catalog')) {
        $servicePath = Join-Path $PYTHON_SRC_ROOT $serviceDirectory
        if (-not (Test-Path -LiteralPath (Join-Path $servicePath 'app.py'))) {
            throw "Expected app.py was not found for $serviceDirectory at $servicePath"
        }
        Write-Log "Found service: $serviceDirectory"
    }

    # Step 2: Copy Python sources into an isolated location.
    Write-Log "`n=== Step 2: Copy Python services to isolated temp directory ==="
    New-Item -ItemType Directory -Path $PYTHON_ROOT -Force | Out-Null

    foreach ($serviceDirectory in @('identity_service', 'booking_management', 'service_catalog')) {
        $source = Join-Path $PYTHON_SRC_ROOT $serviceDirectory
        $destination = Join-Path $PYTHON_ROOT $serviceDirectory
        New-Item -ItemType Directory -Path $destination -Force | Out-Null
        Get-ChildItem -LiteralPath $source -Filter '*.py' -File |
            Copy-Item -Destination $destination -Force
        Write-Log "Copied $serviceDirectory Python modules to isolated directory."
    }

    # Step 3: Build API and apply migrations to an isolated SQLite database.
    Write-Log "`n=== Step 3: Build C# API and apply EF Core migrations ==="
    $previousDatabasePath = $env:Feedback__DatabasePath
    $env:Feedback__DatabasePath = $CSHARP_DB

    try {
        $buildOutput = & dotnet build $ApiProject --configuration Debug --nologo 2>&1
        $buildExitCode = $LASTEXITCODE
        foreach ($line in $buildOutput) { Write-Log "$line" }
        if ($buildExitCode -ne 0) {
            throw "C# API build failed with exit code $buildExitCode."
        }

        $previousLocation = Get-Location
        try {
            Set-Location $ProjectRoot
            $toolRestoreOutput = & dotnet tool restore 2>&1
            $toolRestoreExitCode = $LASTEXITCODE
            foreach ($line in $toolRestoreOutput) { Write-Log "$line" }
            if ($toolRestoreExitCode -ne 0) {
                throw "Local .NET tool restore failed with exit code $toolRestoreExitCode."
            }

            $migrationOutput = & dotnet tool run dotnet-ef database update --project $ApiProject 2>&1
            $migrationExitCode = $LASTEXITCODE
            foreach ($line in $migrationOutput) { Write-Log "$line" }
            if ($migrationExitCode -ne 0) {
                throw "EF Core migration failed with exit code $migrationExitCode."
            }
        }
        finally {
            Set-Location $previousLocation
        }
    }
    finally {
        if ($null -eq $previousDatabasePath) {
            Remove-Item Env:\Feedback__DatabasePath -ErrorAction SilentlyContinue
        }
        else {
            $env:Feedback__DatabasePath = $previousDatabasePath
        }
    }

    if (-not (Test-Path -LiteralPath $CSHARP_DB)) {
        throw "C# Feedback database was not created at: $CSHARP_DB"
    }

    $feedbackTableCount = Invoke-SqliteScalar `
        -DbPath $CSHARP_DB `
        -Query "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='Feedback'"
    if ($feedbackTableCount -ne 1) {
        throw 'Feedback table was not created in the isolated C# database.'
    }
    Write-Log 'C# Feedback database and Feedback table verified.'

    # Step 4: Start Python services. Each process receives isolated database defaults
    # because the service source is copied into this run's unique temporary folder.
    Write-Log "`n=== Step 4: Start Python services ==="

    $pythonCommonEnvironment = @{
        FLASK_DEBUG = '0'
        APP_ENV = 'development'
        PYTHONUNBUFFERED = '1'
        PYTHONUTF8 = '1'
    }

    $catalogProcess = Start-ProcessAndTrack `
        -Name 'Service Catalog' `
        -FilePath 'python' `
        -Arguments '-m service_catalog.app' `
        -WorkingDirectory $PYTHON_ROOT `
        -Environment ($pythonCommonEnvironment + @{ PORT = $PORT_CATALOG })

    $identityProcess = Start-ProcessAndTrack `
        -Name 'Identity Service' `
        -FilePath 'python' `
        -Arguments '-m identity_service.app' `
        -WorkingDirectory $PYTHON_ROOT `
        -Environment ($pythonCommonEnvironment + @{
            PORT = $PORT_IDENTITY
            JWT_SECRET_KEY = $JWT_SECRET_KEY
            ADMIN_REGISTRATION_KEY = $ADMIN_REG_KEY
            PROVIDER_REGISTRATION_KEY = $PROVIDER_REG_KEY
        })

    $bookingProcess = Start-ProcessAndTrack `
        -Name 'Booking Management' `
        -FilePath 'python' `
        -Arguments '-m booking_management.app' `
        -WorkingDirectory $PYTHON_ROOT `
        -Environment ($pythonCommonEnvironment + @{
            PORT = $PORT_BOOKING
            IDENTITY_SERVICE_URL = $BASE_IDENTITY
            SERVICE_CATALOG_URL = $BASE_CATALOG
        })

    Wait-Health -BaseUrl $BASE_CATALOG -Name 'Service Catalog' -TimeoutSeconds 60 -ProcessRecord $catalogProcess
    Wait-Health -BaseUrl $BASE_IDENTITY -Name 'Identity Service' -TimeoutSeconds 60 -ProcessRecord $identityProcess
    Wait-Health -BaseUrl $BASE_BOOKING -Name 'Booking Service' -TimeoutSeconds 60 -ProcessRecord $bookingProcess

    # Step 5: Start the built API DLL directly. This avoids launchSettings.json,
    # dotnet run's extra parent process, and unconsumed redirected process pipes.
    Write-Log "`n=== Step 5: Start C# Feedback API ==="
    $apiDll = Join-Path $ApiWorkingDirectory 'bin\Debug\net10.0\HomeFix.Feedback.Api.dll'
    if (-not (Test-Path -LiteralPath $apiDll)) {
        throw "Built API DLL not found: $apiDll"
    }

    $csharpEnvironment = @{
        ASPNETCORE_URLS = $BASE_CS
        ASPNETCORE_ENVIRONMENT = 'Development'
        IDENTITY_SERVICE_URL = $BASE_IDENTITY
        BOOKING_SERVICE_URL = $BASE_BOOKING
        Feedback__DatabasePath = $CSHARP_DB
        DOTNET_NOLOGO = '1'
        DOTNET_CLI_TELEMETRY_OPTOUT = '1'
    }

    $apiProcess = Start-ProcessAndTrack `
        -Name 'CSharp Feedback API' `
        -FilePath 'dotnet' `
        -Arguments ('"{0}"' -f $apiDll) `
        -WorkingDirectory $ApiWorkingDirectory `
        -Environment $csharpEnvironment

    Wait-Health `
        -BaseUrl $BASE_CS `
        -Name 'C# Feedback API' `
        -TimeoutSeconds 60 `
        -ProbePath '/openapi/v1.json' `
        -ProcessRecord $apiProcess

    # Step 6: Execute the ten real HTTP scenarios.
    Write-Log "`n=== Step 6: E2E Test Scenarios ==="
    Write-Log "Booking preferred_date sample (ISO 8601 with offset): $(Get-FuturePreferredDate)"

    # Scenario 1: Successful feedback creation and persistence.
    # Initialize shared state because Scenarios 2 and 4 depend on this scenario.
    $custA = $null
    $bookingA = $null
    Write-Log "`n--- Scenario 1: Successful feedback ---"
    try {
        $custA = New-TestCustomer -NamePrefix 'customer-a'
        Write-Log "  Customer A registered: $($custA.Email) (role=$($custA.Role))"

        $serviceA = Get-TestService
        Write-Log "  Using service: $($serviceA.name) (id=$($serviceA.id))"

        $bookingA = Complete-BookingLifecycle -CustomerToken $custA.Token -Service $serviceA
        Write-Log "  Booking completed: $($bookingA.BookingCode)"

        $feedbackA = Submit-Feedback `
            -Token $custA.Token `
            -BookingCode $bookingA.BookingCode `
            -Rating 5 `
            -Comment 'Excellent service and professional technician.'

        Assert-Status -Expected 201 -Actual $feedbackA.StatusCode -Scenario 1 -TestName 'Successful feedback creation'
        Assert-True -Condition ($feedbackA.Body.rating -eq 5) -Scenario 1 -TestName 'Rating persisted in API response'
        Assert-True -Condition ($feedbackA.Body.comment -eq 'Excellent service and professional technician.') -Scenario 1 -TestName 'Comment persisted in API response'

        $bookingCodeSql = $bookingA.BookingCode.Replace("'", "''")
        $persistedCount = Invoke-SqliteScalar -DbPath $CSHARP_DB -Query "SELECT COUNT(*) FROM Feedback WHERE BookingCode = '$bookingCodeSql'"
        Assert-True -Condition ($persistedCount -eq 1) -Scenario 1 -TestName 'Feedback persisted in C# SQLite database'
    }
    catch {
        $script:E2E_FAILED = $true
        Write-Log "FAIL [Scenario 1] Exception: $_"
    }

    # Scenario 2 depends on the completed booking created in Scenario 1.
    Write-Log "`n--- Scenario 2: Booking ownership ---"
    try {
        if ($null -eq $bookingA -or [string]::IsNullOrWhiteSpace([string]$bookingA.BookingCode)) {
            Write-Log 'SKIP [Scenario 2] Prerequisite failed: Scenario 1 did not create a completed booking.'
        }
        else {
            $custB = New-TestCustomer -NamePrefix 'customer-b'
            $ownershipResponse = Submit-Feedback `
                -Token $custB.Token `
                -BookingCode $bookingA.BookingCode `
                -Rating 4 `
                -Comment "Trying to submit for another customer's booking."
            Assert-Status -Expected 403 -Actual $ownershipResponse.StatusCode -Scenario 2 -TestName 'Another customer cannot submit feedback'
        }
    }
    catch {
        $script:E2E_FAILED = $true
        Write-Log "FAIL [Scenario 2] Exception: $_"
    }

    # Scenario 3: A confirmed but unpaid/uncompleted booking cannot be reviewed.
    Write-Log "`n--- Scenario 3: Incomplete booking ---"
    try {
        $custC = New-TestCustomer -NamePrefix 'customer-c'
        $serviceC = Get-TestService

        $createC = Invoke-JsonRequest `
            -Uri "$BASE_BOOKING/repair-requests" `
            -Method POST `
            -Headers @{ Authorization = "Bearer $($custC.Token)" } `
            -Body @{
                service_id = $serviceC.id
                address = '456 Test Avenue'
                problem_description = 'Incomplete booking test'
                preferred_date = (Get-FuturePreferredDate)
            }

        if ($createC.StatusCode -lt 200 -or $createC.StatusCode -ge 300) {
            throw "Incomplete test booking creation failed with HTTP $($createC.StatusCode)."
        }

        $bookingCodeC = [string]$createC.Body.booking_code
        if ([string]::IsNullOrWhiteSpace($bookingCodeC)) {
            throw 'Incomplete booking creation response did not contain booking_code.'
        }

        $adminC = New-TestAdmin
        $bookingRecordC = Get-AdminBookingRecordForCreatedBooking `
            -AdminToken $adminC.Token `
            -CreatedBooking $createC.Body

        $confirmC = Invoke-JsonRequest `
            -Uri "$BASE_BOOKING/admin/repair-requests/$($bookingRecordC.id)/status" `
            -Method PATCH `
            -Headers @{ Authorization = "Bearer $($adminC.Token)" } `
            -Body @{ status = 'CONFIRMED' }
        if ($confirmC.StatusCode -lt 200 -or $confirmC.StatusCode -ge 300) {
            throw "Could not confirm incomplete test booking (HTTP $($confirmC.StatusCode))."
        }

        # Deliberately do not pay for or complete this booking.
        $incompleteFeedback = Submit-Feedback `
            -Token $custC.Token `
            -BookingCode $bookingCodeC `
            -Rating 5 `
            -Comment 'Should not be accepted before completion.'
        Assert-Status -Expected 409 -Actual $incompleteFeedback.StatusCode -Scenario 3 -TestName 'Incomplete booking feedback rejected'
    }
    catch {
        $script:E2E_FAILED = $true
        Write-Log "FAIL [Scenario 3] Exception: $_"
    }

    # Scenario 4 also depends on Scenario 1's completed booking and feedback.
    Write-Log "`n--- Scenario 4: Duplicate feedback ---"
    try {
        if ($null -eq $bookingA -or $null -eq $custA) {
            Write-Log 'SKIP [Scenario 4] Prerequisite failed: Scenario 1 did not create feedback.'
        }
        else {
            $duplicateResponse = Submit-Feedback `
                -Token $custA.Token `
                -BookingCode $bookingA.BookingCode `
                -Rating 3 `
                -Comment 'Duplicate attempt.'
            Assert-Status -Expected 409 -Actual $duplicateResponse.StatusCode -Scenario 4 -TestName 'Duplicate feedback rejected'
        }
    }
    catch {
        $script:E2E_FAILED = $true
        Write-Log "FAIL [Scenario 4] Exception: $_"
    }

    # Scenario 5: Only customers may submit feedback.
    Write-Log "`n--- Scenario 5: Role restrictions ---"
    try {
        $custD = New-TestCustomer -NamePrefix 'customer-d'
        $serviceD = Get-TestService
        $bookingD = Complete-BookingLifecycle -CustomerToken $custD.Token -Service $serviceD

        $adminD = New-TestAdmin
        $adminFeedback = Submit-Feedback `
            -Token $adminD.Token `
            -BookingCode $bookingD.BookingCode `
            -Rating 5 `
            -Comment 'Admin should not be allowed.'
        Assert-Status -Expected 403 -Actual $adminFeedback.StatusCode -Scenario 5 -TestName 'ADMIN cannot submit feedback'

        $providerD = New-TestProvider
        $providerFeedback = Submit-Feedback `
            -Token $providerD.Token `
            -BookingCode $bookingD.BookingCode `
            -Rating 4 `
            -Comment 'Provider should not be allowed.'
        Assert-Status -Expected 403 -Actual $providerFeedback.StatusCode -Scenario 5 -TestName 'PROVIDER cannot submit feedback'
    }
    catch {
        $script:E2E_FAILED = $true
        Write-Log "FAIL [Scenario 5] Exception: $_"
    }

    # Scenario 6: Ratings outside the allowed range are rejected.
    Write-Log "`n--- Scenario 6: Invalid rating ---"
    try {
        $custE = New-TestCustomer -NamePrefix 'customer-e'
        $serviceE = Get-TestService
        $bookingE = Complete-BookingLifecycle -CustomerToken $custE.Token -Service $serviceE

        $ratingZero = Submit-Feedback -Token $custE.Token -BookingCode $bookingE.BookingCode -Rating 0
        Assert-Status -Expected 400 -Actual $ratingZero.StatusCode -Scenario 6 -TestName 'Rating 0 rejected'

        $ratingSix = Submit-Feedback -Token $custE.Token -BookingCode $bookingE.BookingCode -Rating 6
        Assert-Status -Expected 400 -Actual $ratingSix.StatusCode -Scenario 6 -TestName 'Rating 6 rejected'
    }
    catch {
        $script:E2E_FAILED = $true
        Write-Log "FAIL [Scenario 6] Exception: $_"
    }

    # Scenario 7: Public statistics include all feedback, not only one page.
    Write-Log "`n--- Scenario 7: Public statistics ---"
    try {
        $custF = New-TestCustomer -NamePrefix 'customer-f'
        $serviceF = Get-TestService
        $beforeStats = Get-ServiceStats -ServiceName $serviceF.name -Page 1 -PageSize 100
        $beforeItems = @($beforeStats.feedback | Where-Object { $null -ne $_ })
        $beforeRatings = @($beforeItems | ForEach-Object { [int]$_.rating })

        $bookingF1 = Complete-BookingLifecycle -CustomerToken $custF.Token -Service $serviceF
        $bookingF2 = Complete-BookingLifecycle -CustomerToken $custF.Token -Service $serviceF
        $createdF1 = Submit-Feedback -Token $custF.Token -BookingCode $bookingF1.BookingCode -Rating 5 -Comment 'Great!'
        $createdF2 = Submit-Feedback -Token $custF.Token -BookingCode $bookingF2.BookingCode -Rating 3 -Comment 'OK.'
        Assert-Status -Expected 201 -Actual $createdF1.StatusCode -Scenario 7 -TestName 'First statistics feedback created'
        Assert-Status -Expected 201 -Actual $createdF2.StatusCode -Scenario 7 -TestName 'Second statistics feedback created'

        $statsAfter = Get-ServiceStats -ServiceName $serviceF.name -Page 1 -PageSize 100
        $allRatings = @($beforeRatings) + @(5, 3)
        $expectedAverage = [math]::Round((($allRatings | Measure-Object -Average).Average), 2, [MidpointRounding]::AwayFromZero)
        $baselineFiveStars = @($beforeRatings | Where-Object { $_ -eq 5 }).Count
        $baselineThreeStars = @($beforeRatings | Where-Object { $_ -eq 3 }).Count

        Assert-True -Condition ($statsAfter.totalReviews -eq ($beforeStats.totalReviews + 2)) -Scenario 7 -TestName 'Total reviews increased by two'
        Assert-True -Condition ([math]::Round([double]$statsAfter.averageRating, 2) -eq $expectedAverage) -Scenario 7 -TestName 'Average rating reflects all reviews'
        Assert-True -Condition ($statsAfter.ratingDistribution.fiveStars -eq ($baselineFiveStars + 1)) -Scenario 7 -TestName 'Five-star distribution incremented'
        Assert-True -Condition ($statsAfter.ratingDistribution.threeStars -eq ($baselineThreeStars + 1)) -Scenario 7 -TestName 'Three-star distribution incremented'
    }
    catch {
        $script:E2E_FAILED = $true
        Write-Log "FAIL [Scenario 7] Exception: $_"
    }

    # Scenario 8: Pagination changes entries but not aggregate statistics.
    Write-Log "`n--- Scenario 8: Pagination ---"
    try {
        $custG = New-TestCustomer -NamePrefix 'customer-g'
        $serviceG = Get-TestService
        $beforePagination = Get-ServiceStats -ServiceName $serviceG.name -Page 1 -PageSize 100

        $bookingG1 = Complete-BookingLifecycle -CustomerToken $custG.Token -Service $serviceG
        $bookingG2 = Complete-BookingLifecycle -CustomerToken $custG.Token -Service $serviceG
        $bookingG3 = Complete-BookingLifecycle -CustomerToken $custG.Token -Service $serviceG

        $createdG1 = Submit-Feedback -Token $custG.Token -BookingCode $bookingG1.BookingCode -Rating 5
        $createdG2 = Submit-Feedback -Token $custG.Token -BookingCode $bookingG2.BookingCode -Rating 4
        $createdG3 = Submit-Feedback -Token $custG.Token -BookingCode $bookingG3.BookingCode -Rating 3
        Assert-Status -Expected 201 -Actual $createdG1.StatusCode -Scenario 8 -TestName 'Pagination feedback 1 created'
        Assert-Status -Expected 201 -Actual $createdG2.StatusCode -Scenario 8 -TestName 'Pagination feedback 2 created'
        Assert-Status -Expected 201 -Actual $createdG3.StatusCode -Scenario 8 -TestName 'Pagination feedback 3 created'

        $encodedServiceG = [System.Uri]::EscapeDataString($serviceG.name)
        $page1Response = Invoke-JsonRequest -Uri "$BASE_CS/api/feedback/services?serviceName=$encodedServiceG&page=1&pageSize=1" -Method GET
        $page2Response = Invoke-JsonRequest -Uri "$BASE_CS/api/feedback/services?serviceName=$encodedServiceG&page=2&pageSize=1" -Method GET

        Assert-Status -Expected 200 -Actual $page1Response.StatusCode -Scenario 8 -TestName 'Page 1 request succeeds'
        Assert-Status -Expected 200 -Actual $page2Response.StatusCode -Scenario 8 -TestName 'Page 2 request succeeds'

        $page1 = $page1Response.Body
        $page2 = $page2Response.Body
        $expectedTotal = $beforePagination.totalReviews + 3
        Assert-True -Condition ($page1.totalReviews -eq $expectedTotal) -Scenario 8 -TestName 'Page 1 totalReviews includes all entries'
        Assert-True -Condition ($page2.totalReviews -eq $expectedTotal) -Scenario 8 -TestName 'Page 2 totalReviews includes all entries'
        Assert-True -Condition ([math]::Round([double]$page1.averageRating, 2) -eq [math]::Round([double]$page2.averageRating, 2)) -Scenario 8 -TestName 'Average rating is invariant across pages'
        Assert-True -Condition ($page1.totalPages -eq $page2.totalPages) -Scenario 8 -TestName 'Total pages is consistent'

        $page1Items = @($page1.feedback | Where-Object { $null -ne $_ })
        $page2Items = @($page2.feedback | Where-Object { $null -ne $_ })
        $differentEntries = $page1Items.Count -eq 1 -and $page2Items.Count -eq 1 -and $page1Items[0].id -ne $page2Items[0].id
        Assert-True -Condition $differentEntries -Scenario 8 -TestName 'Page 1 and page 2 contain different feedback entries'
    }
    catch {
        $script:E2E_FAILED = $true
        Write-Log "FAIL [Scenario 8] Exception: $_"
    }

    # Scenario 9: Public output contains no customer identifiers or booking codes.
    Write-Log "`n--- Scenario 9: Privacy ---"
    try {
        # Keep this scenario independent: it creates its own real feedback
        # record instead of assuming an earlier scenario succeeded.
        $privacyCustomer = New-TestCustomer -NamePrefix 'customer-privacy'
        $serviceForPrivacy = Get-TestService
        $privacyBooking = Complete-BookingLifecycle `
            -CustomerToken $privacyCustomer.Token `
            -Service $serviceForPrivacy
        $privacyFeedback = Submit-Feedback `
            -Token $privacyCustomer.Token `
            -BookingCode $privacyBooking.BookingCode `
            -Rating 4 `
            -Comment 'Privacy verification feedback.'

        Assert-Status -Expected 201 -Actual $privacyFeedback.StatusCode -Scenario 9 -TestName 'Privacy fixture feedback created'

        $privacyStats = Get-ServiceStats -ServiceName $serviceForPrivacy.name -Page 1 -PageSize 100
        $privacyEntries = @($privacyStats.feedback | Where-Object { $null -ne $_ })
        $privacyJson = $privacyStats | ConvertTo-Json -Depth 20 -Compress

        Assert-True -Condition ($privacyEntries.Count -gt 0) -Scenario 9 -TestName 'Public response contains feedback entries to inspect'
        Assert-True -Condition ($privacyJson -notmatch '(?i)customerId') -Scenario 9 -TestName 'No customerId in public response'
        Assert-True -Condition ($privacyJson -notmatch '(?i)"email"') -Scenario 9 -TestName 'No email in public response'
        Assert-True -Condition ($privacyJson -notmatch '(?i)"phone"') -Scenario 9 -TestName 'No phone in public response'
        Assert-True -Condition ($privacyJson -notmatch '(?i)bookingCode') -Scenario 9 -TestName 'No bookingCode in public entries'
        Assert-True -Condition ($privacyJson -notmatch '(?i)token') -Scenario 9 -TestName 'No JWT/token in public response'
    }
    catch {
        $script:E2E_FAILED = $true
        Write-Log "FAIL [Scenario 9] Exception: $_"
    }

    # Scenario 10: Booking dependency failure returns 503 while C# API stays up.
    Write-Log "`n--- Scenario 10: Dependency failure ---"
    try {
        $custH = New-TestCustomer -NamePrefix 'customer-h'
        $serviceH = Get-TestService
        $bookingH = Complete-BookingLifecycle -CustomerToken $custH.Token -Service $serviceH

        $bookingProcessRecord = $script:Processes |
            Where-Object { $_.Name -eq 'Booking Management' } |
            Select-Object -First 1

        if ($null -eq $bookingProcessRecord) {
            throw 'Tracked Booking Management process was not found.'
        }

        if (-not $bookingProcessRecord.Process.HasExited) {
            $bookingProcessRecord.Process.Kill()
            if (-not $bookingProcessRecord.Process.WaitForExit(5000)) {
                throw 'Booking Management process did not stop in time.'
            }
        }
        Write-Log 'Booking Management service stopped to simulate dependency failure.'

        $dependencyFailure = Submit-Feedback `
            -Token $custH.Token `
            -BookingCode $bookingH.BookingCode `
            -Rating 5
        Assert-Status -Expected 503 -Actual $dependencyFailure.StatusCode -Scenario 10 -TestName 'Booking service failure returns 503'

        $openApiAfterFailure = Invoke-JsonRequest -Uri "$BASE_CS/openapi/v1.json" -Method GET
        Assert-Status -Expected 200 -Actual $openApiAfterFailure.StatusCode -Scenario 10 -TestName 'C# API remains available after Booking failure'
    }
    catch {
        $script:E2E_FAILED = $true
        Write-Log "FAIL [Scenario 10] Exception: $_"
    }
}
catch {
    $script:E2E_FAILED = $true
    Write-Log "FATAL E2E setup/execution error: $_"
    if ($_.ScriptStackTrace) {
        Write-Log "Stack trace: $($_.ScriptStackTrace)"
    }
}
finally {
    Stop-AllProcesses
}

# ---------------------------------------------------------------------------
# Final summary and exit code
# ---------------------------------------------------------------------------
Write-Log "`n=== E2E Test Summary ==="
if ($script:E2E_FAILED) {
    Write-Log "RESULT: FAILED. Temporary files and process logs preserved at: $E2E_ROOT"
    Write-Log "Review e2e.log and process-logs\*.stderr.log / *.stdout.log for diagnostics."
    exit 1
}

Write-Log 'RESULT: ALL 10 E2E SCENARIOS PASSED.'
try {
    Remove-Item -LiteralPath $E2E_ROOT -Recurse -Force -ErrorAction Stop
    Write-Host "Temporary E2E directory cleaned: $E2E_ROOT"
}
catch {
    Write-Host "Warning: could not remove temporary E2E directory $E2E_ROOT : $_"
}
exit 0
