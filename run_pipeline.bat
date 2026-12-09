@echo off
cd /d "%~dp0"
echo Installing required packages...
py -m pip install -r requirements.txt
if errorlevel 1 goto error
echo.
echo Starting daily stock data download...
py src\download_prices.py
if errorlevel 1 goto error
echo.
echo Pipeline finished. Check the data folder.
pause
exit /b 0
:error
echo.
echo The pipeline encountered an error. Read the message above.
pause
exit /b 1
