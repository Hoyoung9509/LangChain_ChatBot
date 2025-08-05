#!/usr/bin/env python3
"""
DualDatabaseService 직접 검색 테스트
"""

import sys
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 현재 디렉토리를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.dual_db_service import DualDatabaseService

def test_dual_search():
    try:
        print("DualDatabaseService search test started...")
        
        # DualDatabaseService 초기화
        dual_db = DualDatabaseService()
        print("DualDatabaseService initialized")
        
        # 통계 확인
        stats = dual_db.get_statistics()
        print(f"Database stats: {stats}")
        
        # 검색 테스트 (낮은 임계값)
        results = dual_db.search_similar_articles('bitcoin', limit=5, similarity_threshold=0.0)
        print(f"Search results (threshold=0.0): {len(results)}")
        
        for i, result in enumerate(results, 1):
            print(f"{i}. Title: {result.get('title', '')[:50]}...")
            print(f"   Similarity: {result.get('similarity', 0):.3f}")
            print(f"   Source: {result.get('source', '')}")
        
        # 최근 뉴스 확인
        recent = dual_db.get_recent_articles(hours=48, limit=5)
        print(f"Recent articles: {len(recent)}")
        
        for i, article in enumerate(recent, 1):
            print(f"{i}. {article.get('title', '')[:50]}...")
        
        print("Test completed!")
        
    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_dual_search()