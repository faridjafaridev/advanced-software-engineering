@echo off
setlocal
set "BIN=%~dp0bin"
set "FW=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319"
if not exist "%FW%\csc.exe" set "FW=%WINDIR%\Microsoft.NET\Framework\v4.0.30319"
if not exist "%FW%\csc.exe" goto no_compiler
if not exist "%BIN%\GradeBridge.Com.dll" goto no_build

"%FW%\csc.exe" /nologo /target:exe /out:"%BIN%\GradeBridge.Tests.exe" /reference:"%BIN%\GradeBridge.Core.dll" /reference:"%BIN%\GradeBridge.Com.dll" "%~dp0tests\Program.cs"
if errorlevel 1 goto no_compile
"%BIN%\GradeBridge.Tests.exe"
exit /b %ERRORLEVEL%

:no_compiler
echo ERROR: csc.exe not found. .NET Framework 4.x is required.
exit /b 1
:no_build
echo ERROR: The component is not built. Run build.bat first.
exit /b 1
:no_compile
echo ERROR: Failed to compile the tests.
exit /b 1
