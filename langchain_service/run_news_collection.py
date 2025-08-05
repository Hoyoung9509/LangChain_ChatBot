#!/usr/bin/env python3
"""
뉴스 수집 실행 스크립트
"""

import os
import sys
import logging
from datetime import datetime

# 현재 디렉토리를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from news_pipeline import NewsPipeline

def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('news_collection.log', encoding='utf-8')
        ]
    )

def main():
    """메인 실행 함수"""
    print("🚀 뉴스 수집 시작")
    print(f"시작 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        # 파이프라인 초기화
        pipeline = NewsPipeline()
        
        # 파이프라인 상태 확인
        print("\n📊 파이프라인 상태 확인...")
        status = pipeline.get_pipeline_status()
        print(f"데이터베이스 통계: {status.get('database_stats', {})}")
        print(f"Redis 상태: {status.get('redis_status', 'unknown')}")
        
        # 증분 업데이트 실행 (최근 6시간)
        print("\n📰 최근 뉴스 수집 시작...")
        results = pipeline.run_incremental_update(hours_back=6)
        
        print("\n✅ 뉴스 수집 완료!")
        print(f"수집: {results['collected_count']}개")
        print(f"전처리: {results['processed_count']}개")
        print(f"저장: {results['saved_count']}개")
        print(f"실행 시간: {results['duration_seconds']:.2f}초")
        
        if results['errors']:
            print(f"⚠️ 오류: {len(results['errors'])}개")
            for i, error in enumerate(results['errors'][:3], 1):
                print(f"  {i}. {error}")
        
        # 저장 후 상태 재확인
        print("\n📊 업데이트 후 통계:")
        final_status = pipeline.get_pipeline_status()
        print(f"데이터베이스 통계: {final_status.get('database_stats', {})}")
        
    except Exception as e:
        logger.error(f"뉴스 수집 실패: {e}")
        print(f"❌ 오류 발생: {e}")
        return 1
    
    print(f"\n🎉 작업 완료: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    return 0

if __name__ == "__main__":
    sys.exit(main())