#!/usr/bin/env python3
"""
Direct NewsData.io API test and save
"""

import sys
import os
import requests
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 현재 디렉토리를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.dual_db_service import DualDatabaseService

def main():
    try:
        print("Direct NewsData.io API test...")
        
        # Direct API call
        url = "https://newsdata.io/api/1/news"
        params = {
            'apikey': 'pub_c87f109d79cf4053bfa48c3cd47e8f6a',
            'q': 'bitcoin',
            'language': 'en',
            'size': 10
        }
        
        response = requests.get(url, params=params)
        print(f"API Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            articles = data.get('results', [])
            print(f"Articles received: {len(articles)}")
            
            # Initialize database
            db = DualDatabaseService()
            print("Database initialized")
            
            # Process articles with content
            formatted_articles = []
            for article in articles:
                description = article.get('description', '')
                if description and description != "ONLY AVAILABLE IN PAID PLANS" and len(description) > 10:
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
                    print("Added article with content")
                else:
                    print("Skipped article without content")
            
            # Save to database
            if formatted_articles:
                saved_count = db.batch_insert_articles(formatted_articles)
                print(f"Saved: {saved_count} articles")
                
                # Get stats
                stats = db.get_statistics()
                print(f"Database stats: {stats}")
            else:
                print("No articles with content to save")
        else:
            print(f"API Error: {response.text}")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()