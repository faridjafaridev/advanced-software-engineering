$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$student = Join-Path $root 'student-service'
$consumer = Join-Path $root 'consumer-service'
python -m pip install -r (Join-Path $student 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'Python dependency installation failed.' }
Push-Location $consumer
try {
    npm.cmd install
    if ($LASTEXITCODE -ne 0) { throw 'Node dependency installation failed.' }
} finally { Pop-Location }
Start-Process powershell.exe -WorkingDirectory $student -ArgumentList '-NoExit', '-Command', 'python app.py'
Start-Process powershell.exe -WorkingDirectory $consumer -ArgumentList '-NoExit', '-Command', 'node app.js'
