@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Starting Microscope Calculator...
python app.py

pause
