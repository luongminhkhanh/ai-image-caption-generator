@echo off
REM Khởi động web app. Mọi dữ liệu (Python, venv, mô hình, file tạm) nằm trong thư mục này (ổ D).
cd /d "%~dp0"
set TMP=%~dp0tmp
set TEMP=%~dp0tmp
set HF_HOME=%~dp0models
set PIP_CACHE_DIR=%~dp0.cache\pip
set UV_CACHE_DIR=%~dp0.cache\uv
set PYTHONIOENCODING=utf-8
"%~dp0venv\Scripts\python.exe" app.py
