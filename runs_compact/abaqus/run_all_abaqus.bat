@echo off
set NAME=mat003_v250_n12
cd /d "%~dp0mat003_v250_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat018_v250_n12
cd /d "%~dp0mat018_v250_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat024_v250_n12
cd /d "%~dp0mat024_v250_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat098_v250_n12
cd /d "%~dp0mat098_v250_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat003_v500_n12
cd /d "%~dp0mat003_v500_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat018_v500_n12
cd /d "%~dp0mat018_v500_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat024_v500_n12
cd /d "%~dp0mat024_v500_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat098_v500_n12
cd /d "%~dp0mat098_v500_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat003_v750_n12
cd /d "%~dp0mat003_v750_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat018_v750_n12
cd /d "%~dp0mat018_v750_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat024_v750_n12
cd /d "%~dp0mat024_v750_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat098_v750_n12
cd /d "%~dp0mat098_v750_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat003_v1000_n12
cd /d "%~dp0mat003_v1000_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat018_v1000_n12
cd /d "%~dp0mat018_v1000_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat024_v1000_n12
cd /d "%~dp0mat024_v1000_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
set NAME=mat098_v1000_n12
cd /d "%~dp0mat098_v1000_n12"
call "C:\SIMULIA\Commands\abq2025le.bat" job=model double=both interactive ask_delete=OFF
call "C:\SIMULIA\Commands\abq2025le.bat" python "%CD%\..\..\..\scripts\extract_abaqus.py" model.odb "%CD%\..\..\..\results\abaqus_%NAME%.csv"
pause
