@echo off
cd "C:\Users\Arijit Mondal\Desktop\e commerce\backend"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
pause