@echo off
setlocal
set "ROOT=%~dp0"
set "BIN=%~dp0bin"
set "FW=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319"
if not exist "%FW%\csc.exe" set "FW=%WINDIR%\Microsoft.NET\Framework\v4.0.30319"
if not exist "%FW%\csc.exe" goto no_compiler
if not exist "%BIN%" mkdir "%BIN%"

echo [1/2] Compiling GradeBridge.Core...
"%FW%\csc.exe" /nologo /target:library /out:"%BIN%\GradeBridge.Core.dll" "%ROOT%src\Core\*.cs"
if errorlevel 1 goto failed

echo [2/2] Compiling GradeBridge.Com...
"%FW%\csc.exe" /nologo /target:library /out:"%BIN%\GradeBridge.Com.dll" /reference:"%BIN%\GradeBridge.Core.dll" "%ROOT%src\Com\*.cs"
if errorlevel 1 goto failed

echo Build completed successfully.
exit /b 0

:no_compiler
echo ERROR: csc.exe not found. .NET Framework 4.x is required.
exit /b 1

:failed
echo ERROR: Build failed. If the component is in use, close the programs using it.
exit /b 1
