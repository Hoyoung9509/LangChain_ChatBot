@echo off
echo "Starting new news crawling..."
cd langchain_service
python news_pipeline.py --incremental --hours 6
pause