@echo off
set NAME=mat024_v1000_n12
cd /d "%~dp0mat024_v1000_n12"
"C:\Program Files\LS-DYNA Suite R16.1 Student\lsdyna\ls-dyna_smp_d_R16.1_180-gd50332dbe5_winx64_ifort190_sse2_studentversion.exe" i=model.k ncpu=2 memory=100m
pause
