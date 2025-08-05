#!/usr/bin/env python3
"""
데이터베이스 스키마 완전 재생성 스크립트
기존 테이블을 삭제하고 새로 생성합니다.
"""

import psycopg2
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def recreate_database_schema():
    """기존 테이블을 삭제하고 완전히 새로 생성"""
    connection_params = {
        'host': 'localhost',
        'port': 5433,
        'database': 'mydb',
        'user': 'myuser',
        'password': 'mypassword'
    }
    
    try:
        with psycopg2.connect(**connection_params) as conn:
            with conn.cursor() as cur:
                logger.info("데이터베이스 연결 성공")
                
                # pgvector 확장 활성화
                cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
                logger.info("pgvector 확장 활성화")
                
                # 기존 테이블 삭제
                cur.execute("DROP TABLE IF EXISTS crypto_news CASCADE;")
                logger.info("기존 crypto_news 테이블 삭제")
                
                # 새 테이블 생성
                cur.execute("""
                    CREATE TABLE crypto_news (
                        id SERIAL PRIMARY KEY,
                        title TEXT NOT NULL,
                        content TEXT,
                        summary TEXT,
                        url TEXT UNIQUE NOT NULL,
                        source TEXT,
                        published_date TIMESTAMP,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        keywords TEXT[],
                        sentiment VARCHAR(20),
                        embedding vector(384),
                        raw_data JSONB
                    );
                """)
                logger.info("crypto_news 테이블 생성 완료")
                
                # 인덱스 생성
                cur.execute("""
                    CREATE INDEX idx_crypto_news_embedding 
                    ON crypto_news USING ivfflat (embedding vector_cosine_ops) 
                    WITH (lists = 100);
                """)
                logger.info("embedding 인덱스 생성")
                
                cur.execute("""
                    CREATE INDEX idx_crypto_news_published_date 
                    ON crypto_news (published_date DESC);
                """)
                logger.info("published_date 인덱스 생성")
                
                cur.execute("""
                    CREATE INDEX idx_crypto_news_source 
                    ON crypto_news (source);
                """)
                logger.info("source 인덱스 생성")
                
                cur.execute("""
                    CREATE INDEX idx_crypto_news_sentiment 
                    ON crypto_news (sentiment);
                """)
                logger.info("sentiment 인덱스 생성")
                
                conn.commit()
                logger.info("✅ 데이터베이스 스키마 재생성 완료")
                
    except Exception as e:
        logger.error(f"❌ 데이터베이스 스키마 재생성 실패: {e}")
        raise

if __name__ == "__main__":
    recreate_database_schema()