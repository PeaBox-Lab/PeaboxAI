
@echo off
call .venv\Scripts\activate.bat
python -m pip install playwright beautifulsoup4
python -m playwright install chromium
echo Local Browser Research installed.
pause
