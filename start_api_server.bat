@echo off
echo Starting FastAPI Server...
cd langchain_service
start "FastAPI Server" python main.py
echo Server started on port 8001
echo Check http://localhost:8001/health
pause