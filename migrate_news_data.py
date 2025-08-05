#!/usr/bin/env python3
"""
뉴스 데이터 마이그레이션 스크립트
기존 crypto_news 테이블에서 분리된 두 데이터베이스로 이동
"""

import sys
import os
import psycopg2
from psycopg2.extras import RealDictCursor
import json
from datetime import datetime

# 현재 디렉토리를 Python 경로에 추가
sys.path.append(os.path.join(os.path.dirname(__file__), 'langchain_service'))

def get_pgvector_connection():
    """PgVector 데이터베이스 연결 (5433 포트)"""
    return psycopg2.connect(
        host="localhost",
        port=5433,
        database="mydb",
        user="myuser",
        password="mypassword"
    )

def get_postgres_connection():
    """PostgreSQL 데이터베이스 연결 (5432 포트)"""
    # 여러 설정 시도
    configs = [
        {"host": "localhost", "port": 5432, "database": "postgres", "user": "postgres", "password": "admin"},
        {"host": "localhost", "port": 5432, "database": "postgres", "user": "postgres", "password": "password"},
        {"host": "localhost", "port": 5432, "database": "postgres", "user": "postgres", "password": "postgres"},
    ]
    
    for config in configs:
        try:
            return psycopg2.connect(**config)
        except Exception as e:
            print(f"연결 실패 ({config}): {e}")
            continue
    
    raise Exception("PostgreSQL 연결 불가")

def create_tables():
    """새로운 테이블 생성"""
    print("📋 테이블 생성 중...")
    
    # PgVector에 요약 테이블 생성
    with get_pgvector_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
            
            cur.execute("""
                CREATE TABLE IF NOT EXISTS crypto_news_summary (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    summary TEXT,
                    url TEXT UNIQUE NOT NULL,
                    source TEXT,
                    published_date TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    keywords TEXT[],
                    sentiment VARCHAR(20),
                    embedding vector(1536),
                    metadata JSONB
                );
            """)
            
            # 인덱스는 데이터 삽입 후 생성
            conn.commit()
            print("✅ PgVector 요약 테이블 생성 완료")
    
    # PgVector 컨테이너에 본문 저장용 데이터베이스 생성
    print("🗄️ 본문 저장용 데이터베이스 생성 중...")
    
    try:
        # 기존 crypto_content_db가 있는지 확인
        with get_pgvector_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1 FROM pg_database WHERE datname = 'crypto_content_db';")
                if not cur.fetchone():
                    cur.execute("CREATE DATABASE crypto_content_db;")
                    conn.commit()
                    print("✅ crypto_content_db 생성 완료")
                else:
                    print("✅ crypto_content_db 이미 존재")
    except Exception as e:
        print(f"⚠️ 데이터베이스 생성 중 오류: {e}")
    
    # 본문 테이블 생성
    try:
        backup_conn = psycopg2.connect(
            host="localhost", port=5433, database="crypto_content_db", 
            user="myuser", password="mypassword"
        )
        
        with backup_conn:
            with backup_conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS crypto_news_content (
                        id SERIAL PRIMARY KEY,
                        url TEXT UNIQUE NOT NULL,
                        title TEXT NOT NULL,
                        content TEXT,
                        raw_html TEXT,
                        published_date TIMESTAMP,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        source TEXT,
                        raw_data JSONB
                    );
                """)
                
                cur.execute("""
                    CREATE INDEX IF NOT EXISTS idx_content_url 
                    ON crypto_news_content (url);
                """)
                
                backup_conn.commit()
        backup_conn.close()
        print("✅ 본문 테이블 생성 완료")
        
    except Exception as e:
        print(f"❌ 본문 테이블 생성 실패: {e}")
        raise

def migrate_data():
    """기존 데이터 마이그레이션"""
    print("🚀 데이터 마이그레이션 시작...")
    
    # 기존 데이터 조회
    with get_pgvector_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM crypto_news ORDER BY id;")
            old_data = cur.fetchall()
    
    print(f"📊 마이그레이션할 데이터: {len(old_data)}개")
    
    if not old_data:
        print("❌ 마이그레이션할 데이터가 없습니다.")
        return False
    
    # 직접 마이그레이션 (DualDatabaseService 없이)
    print("📝 직접 데이터 삽입 시작...")
    
    success_count = 0
    
    # 임베딩 생성 함수
    def simple_embedding():
        """임시 임베딩 (1536차원 0벡터)"""
        return [0.0] * 1536
    
    for i, record in enumerate(old_data):
        try:
            url = record['url']
            title = record['title'] or ''
            content = record.get('content', '')
            summary = record.get('summary', '')
            source = record.get('source', '')
            published_date = record['published_date'] or datetime.now()
            keywords = record.get('keywords', []) or []
            sentiment = record.get('sentiment', 'neutral')
            
            # 1. 요약을 PgVector에 저장
            with get_pgvector_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT id FROM crypto_news_summary WHERE url = %s", (url,))
                    if not cur.fetchone():
                        embedding = simple_embedding()
                        
                        cur.execute("""
                            INSERT INTO crypto_news_summary 
                            (title, summary, url, source, published_date, keywords, sentiment, embedding, metadata)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """, (
                            title, summary, url, source, published_date,
                            keywords, sentiment, embedding,
                            json.dumps({'migrated': True})
                        ))
                        conn.commit()
            
            # 2. 본문을 백업 DB에 저장
            backup_conn = psycopg2.connect(
                host="localhost", port=5433, database="crypto_content_db",
                user="myuser", password="mypassword"
            )
            
            with backup_conn:
                with backup_conn.cursor() as cur:
                    cur.execute("SELECT id FROM crypto_news_content WHERE url = %s", (url,))
                    if not cur.fetchone():
                        cur.execute("""
                            INSERT INTO crypto_news_content 
                            (url, title, content, raw_html, published_date, source, raw_data)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """, (
                            url, title, content, '', published_date, source,
                            json.dumps({'migrated': True})
                        ))
                        backup_conn.commit()
            backup_conn.close()
            
            success_count += 1
            if (i + 1) % 10 == 0:
                print(f"✅ {i + 1}/{len(old_data)} 처리 완료")
                
        except Exception as e:
            print(f"❌ 레코드 {i+1} 마이그레이션 실패: {e}")
            continue
    
    print(f"🎉 마이그레이션 완료: {success_count}/{len(old_data)} 성공")
    
    # 인덱스 생성
    print("📊 인덱스 생성 중...")
    try:
        with get_pgvector_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE INDEX IF NOT EXISTS idx_summary_embedding 
                    ON crypto_news_summary USING ivfflat (embedding vector_cosine_ops) 
                    WITH (lists = 10);
                """)
                conn.commit()
        print("✅ 인덱스 생성 완료")
    except Exception as e:
        print(f"⚠️ 인덱스 생성 실패: {e}")
    
    return success_count > 0

def verify_migration():
    """마이그레이션 결과 확인"""
    print("🔍 마이그레이션 결과 확인...")
    
    # PgVector 요약 테이블 확인
    with get_pgvector_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM crypto_news_summary;")
            summary_count = cur.fetchone()[0]
            print(f"📊 요약 테이블: {summary_count}개")
            
            if summary_count > 0:
                cur.execute("SELECT title FROM crypto_news_summary LIMIT 3;")
                samples = cur.fetchall()
                print("📝 요약 테이블 샘플:")
                for i, sample in enumerate(samples, 1):
                    print(f"  {i}. {sample[0][:50]}...")
    
    # 백업 본문 테이블 확인
    try:
        backup_conn = psycopg2.connect(
            host="localhost", port=5433, database="crypto_content_db",
            user="myuser", password="mypassword"
        )
        with backup_conn:
            with backup_conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM crypto_news_content;")
                content_count = cur.fetchone()[0]
                print(f"📊 본문 테이블 (백업 DB): {content_count}개")
                
                if content_count > 0:
                    cur.execute("SELECT title FROM crypto_news_content LIMIT 3;")
                    samples = cur.fetchall()
                    print("📝 본문 테이블 샘플:")
                    for i, sample in enumerate(samples, 1):
                        print(f"  {i}. {sample[0][:50]}...")
        backup_conn.close()
    except Exception as e:
        print(f"❌ 본문 테이블 확인 실패: {e}")

def main():
    """메인 실행 함수"""
    print("🔄 뉴스 데이터 마이그레이션 시작")
    print("=" * 50)
    
    try:
        # 1. 테이블 생성
        create_tables()
        
        # 2. 데이터 마이그레이션
        if migrate_data():
            # 3. 결과 확인
            verify_migration()
            print("\n🎉 마이그레이션 성공!")
        else:
            print("\n💥 마이그레이션 실패!")
            return 1
            
    except Exception as e:
        print(f"💥 마이그레이션 중 오류: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())