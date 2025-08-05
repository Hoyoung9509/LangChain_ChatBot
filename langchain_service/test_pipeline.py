#!/usr/bin/env python3
"""
뉴스 파이프라인 테스트 스크립트
"""

import sys
import os
import json
from datetime import datetime

# 현재 디렉토리를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from news_pipeline import NewsPipeline

def test_services():
    """각 서비스 개별 테스트"""
    print("=" * 50)
    print("서비스 개별 테스트 시작")
    print("=" * 50)
    
    try:
        # 뉴스 수집기 테스트
        print("\n1. 뉴스 수집기 테스트")
        from services.news_collector import NewsCollector
        collector = NewsCollector()
        
        # 캐시 확인
        cached = collector.load_from_cache()
        print(f"캐시된 뉴스: {len(cached)}개")
        
        # 소량 뉴스 수집 테스트
        articles = collector.collect_all_news(hours_back=6)
        print(f"수집된 뉴스: {len(articles)}개")
        
        if articles:
            print(f"첫 번째 뉴스: {articles[0]['title'][:50]}...")
        
        # 2. 전처리기 테스트
        print("\n2. 뉴스 전처리기 테스트")
        from services.news_preprocessor import NewsPreprocessor
        preprocessor = NewsPreprocessor()
        
        if articles:
            sample_article = articles[0]
            processed = preprocessor.preprocess_article(sample_article)
            print(f"원본 제목: {sample_article['title']}")
            print(f"요약: {processed.summary}")
            print(f"키워드: {processed.keywords}")
            print(f"감정: {processed.sentiment}")
        
        # 3. PgVector 서비스 테스트
        print("\n3. PgVector 서비스 테스트")
        from services.pgvector_service import PgVectorService
        pgvector = PgVectorService()
        
        # 통계 조회
        stats = pgvector.get_statistics()
        print(f"데이터베이스 통계: {json.dumps(stats, indent=2, ensure_ascii=False)}")
        
        # 최근 기사 조회
        recent = pgvector.get_recent_articles(hours=24, limit=5)
        print(f"최근 기사: {len(recent)}개")
        
        print("\n✅ 모든 서비스 테스트 완료")
        
    except Exception as e:
        print(f"❌ 서비스 테스트 실패: {e}")
        return False
    
    return True

def test_full_pipeline():
    """전체 파이프라인 테스트"""
    print("\n" + "=" * 50)
    print("전체 파이프라인 테스트 시작")
    print("=" * 50)
    
    try:
        pipeline = NewsPipeline()
        
        # 파이프라인 상태 확인
        status = pipeline.get_pipeline_status()
        print(f"파이프라인 상태: {json.dumps(status, indent=2, ensure_ascii=False)}")
        
        # 소량 데이터로 테스트 실행
        print("\n소량 데이터로 파이프라인 테스트 실행...")
        results = pipeline.run_pipeline(hours_back=6, use_cache=True)
        
        print(f"\n파이프라인 실행 결과:")
        print(f"수집: {results['collected_count']}개")
        print(f"전처리: {results['processed_count']}개") 
        print(f"저장: {results['saved_count']}개")
        print(f"실행 시간: {results['duration_seconds']:.2f}초")
        
        if results['errors']:
            print(f"오류: {len(results['errors'])}개")
            for error in results['errors'][:3]:  # 처음 3개만 출력
                print(f"  - {error}")
        
        print("\n✅ 전체 파이프라인 테스트 완료")
        return True
        
    except Exception as e:
        print(f"❌ 파이프라인 테스트 실패: {e}")
        return False

def test_search_functionality():
    """검색 기능 테스트"""
    print("\n" + "=" * 50)
    print("검색 기능 테스트 시작")
    print("=" * 50)
    
    try:
        from services.pgvector_service import PgVectorService
        pgvector = PgVectorService()
        
        # 유사도 검색 테스트
        search_queries = ["비트코인 가격", "이더리움", "암호화폐 시장"]
        
        for query in search_queries:
            print(f"\n검색어: '{query}'")
            results = pgvector.search_similar_articles(query, limit=3)
            print(f"검색 결과: {len(results)}개")
            
            for i, article in enumerate(results, 1):
                print(f"  {i}. {article['title'][:50]}... (유사도: {article['similarity']:.3f})")
        
        # 키워드 검색 테스트
        print(f"\n키워드 검색 테스트: ['bitcoin', 'btc']")
        keyword_results = pgvector.get_articles_by_keywords(['bitcoin', 'btc'], limit=3)
        print(f"키워드 검색 결과: {len(keyword_results)}개")
        
        # 감정별 검색 테스트
        for sentiment in ['positive', 'negative', 'neutral']:
            sentiment_results = pgvector.get_articles_by_sentiment(sentiment, limit=2)
            print(f"{sentiment} 감정 기사: {len(sentiment_results)}개")
        
        print("\n✅ 검색 기능 테스트 완료")
        return True
        
    except Exception as e:
        print(f"❌ 검색 기능 테스트 실패: {e}")
        return False

def main():
    """메인 테스트 함수"""
    print("코인 뉴스 파이프라인 테스트 시작")
    print(f"테스트 시작 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    test_results = []
    
    # 1. 서비스 개별 테스트
    test_results.append(("서비스 개별 테스트", test_services()))
    
    # 2. 전체 파이프라인 테스트
    test_results.append(("전체 파이프라인 테스트", test_full_pipeline()))
    
    # 3. 검색 기능 테스트
    test_results.append(("검색 기능 테스트", test_search_functionality()))
    
    # 결과 요약
    print("\n" + "=" * 50)
    print("테스트 결과 요약")
    print("=" * 50)
    
    passed = 0
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n전체 테스트: {passed}/{len(test_results)} 통과")
    print(f"테스트 종료 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if passed == len(test_results):
        print("\n🎉 모든 테스트가 성공적으로 완료되었습니다!")
        return 0
    else:
        print(f"\n⚠️  {len(test_results) - passed}개 테스트가 실패했습니다.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)