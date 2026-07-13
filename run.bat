@echo off
title Nail Master Bot
:loop
echo [%date% %time%] Bot started...
python bot.py
echo [%date% %time%] Bot crashed. Restarting in 5 seconds...
timeout /t 5 /nobreak >nul
goto loop
