@echo off
setlocal
set "BIN=%~dp0bin"
set "FW=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319"
if not exist "%FW%\regasm.exe" set "FW=%WINDIR%\Microsoft.NET\Framework\v4.0.30319"
if not exist "%FW%\regasm.exe" goto no_regasm
net session >nul 2>&1
if errorlevel 1 goto no_admin
if not exist "%BIN%\GradeBridge.Com.dll" goto no_build

"%FW%\regasm.exe" /nologo "%BIN%\GradeBridge.Com.dll" /codebase /tlb:"%BIN%\GradeBridge.Com.tlb"
if errorlevel 1 goto failed
echo Registration completed successfully.
exit /b 0

:no_regasm
echo ERROR: regasm.exe not found. .NET Framework 4.x is required.
exit /b 1
:no_admin
echo ERROR: Administrator rights are required. Open the terminal with "Run as administrator".
exit /b 1
:no_build
echo ERROR: The component is not built. Run build.bat first.
exit /b 1
:failed
echo ERROR: Registration failed. See the regasm message above.
exit /b 1
