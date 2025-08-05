@echo off
echo "Starting data migration..."
cd langchain_service
python ../migrate_news_data.py
pause