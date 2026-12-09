@echo off
rem ---- Register the component in the Windows registry (needs Administrator) ----
net session >nul 2>&1
if errorlevel 1 (echo Please run this file as Administrator. & pause & exit /b 1)
set FW=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319
if not exist "%FW%\regasm.exe" set FW=%WINDIR%\Microsoft.NET\Framework\v4.0.30319
"%FW%\regasm.exe" "%~dp0SaeInvoice.dll" /codebase /tlb:"%~dp0SaeInvoice.tlb"
echo.
echo Registered. ProgID = Sae.InvoiceCalculator
echo Test with:  cscript test.vbs
pause
