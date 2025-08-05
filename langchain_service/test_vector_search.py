#!/usr/bin/env python3
"""
VectorService 검색 테스트
"""

import sys
import os
import asyncio
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 현재 디렉토리를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.vector_service import VectorService

async def test_vector_search():
    try:
        print("VectorService search test started...")
        
        # VectorService 초기화
        vs = VectorService()
        await vs.initialize()
        print("VectorService initialized")
        
        # 벡터 검색 테스트
        results = await vs.vector_search('bitcoin', 5)
        print(f"Search results: {len(results)}")
        
        for i, result in enumerate(results, 1):
            print(f"{i}. Title: {result.get('title', '')[:50]}...")
            print(f"   Similarity: {result.get('similarity', 0):.3f}")
            print(f"   Source: {result.get('source', '')}")
        
        # 데이터베이스 통계
        stats = await vs.get_database_stats()
        print(f"Database stats: {stats}")
        
        print("Test completed successfully!")
        
    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_vector_search())