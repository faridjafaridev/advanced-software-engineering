@echo off
REM File: unregister.bat  - Run as Administrator
regsvr32 /u /n /i:"%~dp0BankAccount.wsc" scrobj.dll
