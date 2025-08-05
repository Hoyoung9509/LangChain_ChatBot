#!/usr/bin/env python3
"""
실제 NewsData.io 뉴스 수집 및 저장
"""

import sys
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 현재 디렉토리를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.news_collector import NewsCollector
from services.dual_db_service import DualDatabaseService

def main():
    try:
        print("Real news collection started...")
        
        # NewsCollector 초기화
        collector = NewsCollector()
        
        # NewsData.io에서 뉴스 수집
        source_config = {
            'url': 'https://newsdata.io/api/1/news',
            'params': {
                'apikey': 'pub_c87f109d79cf4053bfa48c3cd47e8f6a',
                'q': 'bitcoin OR cryptocurrency OR crypto OR ethereum',
                'language': 'en',
                'size': 15
            }
        }
        
        articles = collector.collect_newsdata_api(source_config)
        print(f"Collection completed: {len(articles)} articles")
        
        if not articles:
            print("No articles collected")
            return
        
        # DualDatabaseService 초기화
        db = DualDatabaseService()
        print("Database service initialized")
        
        # 뉴스 데이터 변환 및 저장 (description이 있는 기사만)
        formatted_articles = []
        for article in articles:
            description = article.get('description', '')
            if description and description != "ONLY AVAILABLE IN PAID PLANS":
                formatted_article = {
                    'title': article.get('title', ''),
                    'content': description,
                    'summary': description[:200] + '...' if len(description) > 200 else description,
                    'url': article.get('link', ''),
                    'source': article.get('source_id', ''),
                    'published_date': article.get('pubDate', ''),
                    'keywords': ['bitcoin', 'cryptocurrency'],
                    'sentiment': 'neutral',
                    'raw_data': article
                }
                formatted_articles.append(formatted_article)
                print(f"Added article: {article.get('title', '')[:50]}...")
            else:
                print(f"Skipped (no content): {article.get('title', '')[:50]}...")
        
        # 배치 저장
        saved_count = db.batch_insert_articles(formatted_articles)
        print(f"Saved: {saved_count} articles")
        
        # 통계 확인
        stats = db.get_statistics()
        print(f"Database stats: {stats}")
        
        print("Real news collection and saving completed!")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()