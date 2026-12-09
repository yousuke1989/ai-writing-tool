@echo off
cd /d "%~dp0"
echo Starting AI Writing Tool...
echo Close this window to stop the app.
echo.
start "" /b cmd /c "timeout /t 5 /nobreak >nul & start http://localhost:8501"
".venv\Scripts\python.exe" -m streamlit run app.py --server.port 8501
pause
