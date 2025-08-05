#!/usr/bin/env python3
"""
NewsData.io API 직접 테스트
"""

import sys
import os
import requests
from datetime import datetime
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 현재 디렉토리를 Python 경로에 추가
sys.path.append(os.path.join(os.path.dirname(__file__), 'langchain_service'))

def test_newsdata_api():
    """NewsData.io API 직접 테스트"""
    
    api_key = "pub_c87f109d79cf4053bfa48c3cd47e8f6a"
    url = "https://newsdata.io/api/1/news"
    
    params = {
        'apikey': api_key,
        'q': 'bitcoin OR cryptocurrency OR crypto OR ethereum',
        'language': 'en',
        'category': 'business,technology',
        'size': 10
    }
    
    try:
        print("🌐 NewsData.io API 테스트 시작...")
        print(f"API 키: {api_key}")
        print(f"검색어: {params['q']}")
        
        response = requests.get(url, params=params, timeout=30)
        
        print(f"\n📡 응답 상태: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"✅ 응답 성공")
            print(f"상태: {data.get('status', 'unknown')}")
            print(f"총 결과: {data.get('totalResults', 0)}")
            
            results = data.get('results', [])
            print(f"📰 가져온 뉴스: {len(results)}개")
            
            if results:
                print("\n📝 첫 3개 뉴스:")
                for i, article in enumerate(results[:3], 1):
                    print(f"\n{i}. {article.get('title', 'No title')}")
                    print(f"   출처: {article.get('source_id', 'Unknown')}")
                    print(f"   링크: {article.get('link', 'No link')}")
                    print(f"   내용: {article.get('description', 'No description')[:100]}...")
                    
                return results
            else:
                print("❌ 뉴스 결과가 없습니다")
                return []
                
        else:
            print(f"❌ API 요청 실패: {response.status_code}")
            print(f"응답: {response.text}")
            return []
            
    except Exception as e:
        print(f"💥 오류 발생: {e}")
        return []

def test_dual_db_service():
    """DualDatabaseService 테스트"""
    
    try:
        print("\n🗄️ DualDatabaseService 테스트...")
        
        from services.dual_db_service import DualDatabaseService
        
        service = DualDatabaseService()
        print("✅ 서비스 초기화 완료")
        
        # 테스트 데이터
        test_article = {
            'title': 'Bitcoin Test News',
            'content': 'This is a test bitcoin news content for testing the dual database service.',
            'summary': 'Test bitcoin news summary',
            'url': f'https://test.com/bitcoin-test-{int(datetime.now().timestamp())}',
            'source': 'TestSource',
            'published_date': datetime.now().isoformat(),
            'keywords': ['bitcoin', 'test'],
            'sentiment': 'neutral'
        }
        
        print("📝 테스트 기사 삽입 중...")
        success = service.insert_news_article(test_article)
        
        if success:
            print("✅ 기사 삽입 성공")
            
            # 통계 확인
            stats = service.get_statistics()
            print(f"📊 데이터베이스 통계: {stats}")
            
            # 검색 테스트
            print("🔍 검색 테스트...")
            results = service.search_similar_articles("bitcoin test", limit=3)
            print(f"검색 결과: {len(results)}개")
            
            return True
        else:
            print("❌ 기사 삽입 실패")
            return False
            
    except Exception as e:
        print(f"💥 DualDatabaseService 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("🧪 뉴스 수집 시스템 테스트")
    print("=" * 50)
    
    # 1. NewsData.io API 테스트
    api_results = test_newsdata_api()
    
    # 2. DualDatabaseService 테스트
    db_success = test_dual_db_service()
    
    print("\n" + "=" * 50)
    print("📋 테스트 결과 요약")
    print("=" * 50)
    print(f"NewsData.io API: {'✅ 성공' if api_results else '❌ 실패'} ({len(api_results)}개 뉴스)")
    print(f"DualDatabaseService: {'✅ 성공' if db_success else '❌ 실패'}")
    
    if api_results and db_success:
        print("\n🎉 모든 테스트 통과! 뉴스 수집 시스템이 정상 작동합니다.")
    else:
        print("\n⚠️ 일부 테스트 실패. 문제를 확인해주세요.")