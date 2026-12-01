@echo off
cd /d "%~dp0"
if exist "C:\Python313\python.exe" (
    "C:\Python313\python.exe" app.py
) else (
    python app.py
)
