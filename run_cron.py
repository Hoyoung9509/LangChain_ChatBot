#!/usr/bin/env python3
"""
뉴스 크롤링 자동화 스케줄러
매 30분마다 뉴스 수집 실행
"""

import schedule
import time
import subprocess
import os
import logging
from datetime import datetime

def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('news_scheduler.log', encoding='utf-8')
        ]
    )

def run_news_collection():
    """뉴스 수집 실행"""
    logger = logging.getLogger(__name__)
    logger.info("뉴스 수집 스케줄 작업 시작")
    
    try:
        # 뉴스 수집 스크립트 실행
        script_path = os.path.join("langchain_service", "run_news_collection.py")
        result = subprocess.run([
            "python", script_path
        ], capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            logger.info("뉴스 수집 완료")
            print(f"✅ {datetime.now().strftime('%H:%M:%S')} - 뉴스 수집 완료")
        else:
            logger.error(f"뉴스 수집 실패: {result.stderr}")
            print(f"❌ {datetime.now().strftime('%H:%M:%S')} - 뉴스 수집 실패")
            
    except Exception as e:
        logger.error(f"스케줄 작업 오류: {e}")
        print(f"❌ {datetime.now().strftime('%H:%M:%S')} - 스케줄 작업 오류: {e}")

def main():
    """메인 스케줄러 함수"""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    print("🕒 뉴스 크롤링 스케줄러 시작")
    print("매 30분마다 뉴스 수집을 실행합니다.")
    print("중단하려면 Ctrl+C를 누르세요.")
    
    # 스케줄 설정
    schedule.every(30).minutes.do(run_news_collection)
    
    # 시작 시 즉시 한 번 실행
    print(f"\n🚀 {datetime.now().strftime('%H:%M:%S')} - 초기 뉴스 수집 시작")
    run_news_collection()
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 스케줄러가 중단되었습니다.")
        logger.info("스케줄러 중단")

if __name__ == "__main__":
    main()