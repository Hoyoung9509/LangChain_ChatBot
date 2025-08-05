@echo off
echo "Starting fresh news collection from NewsData.io..."
cd langchain_service
python news_pipeline.py --incremental --hours 12
echo "News collection completed"
pause