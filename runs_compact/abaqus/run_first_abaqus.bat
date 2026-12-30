@echo off
set NAME=mat024_v1000_n12
cd /d "%~dp0mat024_v1000_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
pause
