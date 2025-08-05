@echo off
echo "뉴스 수집 시작..."
cd /d "%~dp0"
python run_news_collection.py
pause