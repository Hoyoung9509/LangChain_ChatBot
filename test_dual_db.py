#!/usr/bin/env python3
"""
DualDatabaseService 테스트 스크립트
"""

import sys
import os
from datetime import datetime

# 현재 디렉토리를 Python 경로에 추가
sys.path.append(os.path.join(os.path.dirname(__file__), 'langchain_service'))

try:
    from services.dual_db_service import DualDatabaseService
    
    print("🧪 DualDatabaseService 테스트 시작")
    
    # 서비스 초기화
    service = DualDatabaseService()
    print("✅ 서비스 초기화 완료")
    
    # 테스트 데이터
    test_article = {
        'title': '비트코인 테스트 뉴스',
        'content': '이것은 테스트용 비트코인 뉴스 본문입니다. 매우 긴 내용이 여기에 들어갑니다.',
        'summary': '비트코인 테스트 뉴스 요약',
        'url': f'https://test.com/bitcoin-{int(datetime.now().timestamp())}',
        'source': 'TestSource',
        'published_date': datetime.now().isoformat(),
        'keywords': ['bitcoin', 'test'],
        'sentiment': 'neutral'
    }
    
    # 기사 삽입 테스트
    print("\n📝 기사 삽입 테스트...")
    success = service.insert_news_article(test_article)
    print(f"기사 삽입: {'성공' if success else '실패'}")
    
    # 통계 조회
    print("\n📊 데이터베이스 통계...")
    stats = service.get_statistics()
    print(f"통계: {stats}")
    
    # 검색 테스트
    print("\n🔍 검색 테스트...")
    results = service.search_similar_articles("비트코인", limit=3)
    print(f"검색 결과: {len(results)}개")
    
    for i, result in enumerate(results, 1):
        print(f"  {i}. {result['title']} (유사도: {result.get('similarity', 0):.3f})")
    
    # 본문 조회 테스트
    if results:
        print("\n📖 본문 조회 테스트...")
        content = service.get_article_content(results[0]['url'])
        if content:
            print(f"본문 길이: {len(content.get('content', ''))} 문자")
        else:
            print("본문 조회 실패")
    
    print("\n🎉 테스트 완료!")
    
except Exception as e:
    print(f"❌ 테스트 실패: {e}")
    import traceback
    traceback.print_exc()