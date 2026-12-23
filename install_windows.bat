@echo off
setlocal
py -3 --version >nul 2>&1
if errorlevel 1 (
  echo Python 3 bulunamadi. https://www.python.org/downloads/ adresinden kurun.
  pause
  exit /b 1
)
py -3 -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo Kurulum tamamlandi. Baslatmak icin: .venv\Scripts\python qrb_osint.py
pause
