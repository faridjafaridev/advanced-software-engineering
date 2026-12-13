@echo off
REM File: register.bat  - Run as Administrator
REM Registers the COM component (creates CLSID / ProgID keys in the registry)
regsvr32 /i:"%~dp0BankAccount.wsc" scrobj.dll
