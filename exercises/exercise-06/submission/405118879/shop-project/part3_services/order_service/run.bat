@echo off
cd /d "%~dp0"
javac -encoding UTF-8 -d out OrderService.java && java -cp out OrderService
pause
