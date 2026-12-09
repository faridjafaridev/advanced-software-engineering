@echo off
rem ---- Build the COM component (uses .NET Framework 4 that ships with Windows) ----
set FW=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319
if not exist "%FW%\csc.exe" set FW=%WINDIR%\Microsoft.NET\Framework\v4.0.30319
"%FW%\csc.exe" /nologo /target:library /out:SaeInvoice.dll InvoiceCalculator.cs
if errorlevel 1 (echo BUILD FAILED & pause & exit /b 1)
echo Build OK: SaeInvoice.dll
echo Next: run register.bat as Administrator
pause
