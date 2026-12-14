
@echo off
title University Survival - Backend

cd /d "%~dp0backend"

call .venv312-new\Scripts\activate.bat

python -m uvicorn app.main:app --reload

pause
