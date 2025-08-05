#!/usr/bin/env python3
"""
PostgreSQL 연결 테스트 스크립트
"""

import psycopg2
import sys

def test_postgres_connection():
    """localhost 5432 PostgreSQL 연결 테스트"""
    
    # 여러 가능한 연결 설정 시도
    connection_configs = [
        {
            'host': 'localhost',
            'port': 5432,
            'database': 'postgres',
            'user': 'postgres',
            'password': 'password'
        },
        {
            'host': 'localhost',
            'port': 5432,
            'database': 'postgres',
            'user': 'postgres',
            'password': 'postgres'
        },
        {
            'host': 'localhost',
            'port': 5432,
            'database': 'postgres',
            'user': 'postgres',
            'password': ''
        }
    ]
    
    for i, config in enumerate(connection_configs, 1):
        try:
            print(f"시도 {i}: {config['user']}@{config['host']}:{config['port']}/{config['database']}")
            conn = psycopg2.connect(**config)
            
            with conn.cursor() as cur:
                cur.execute("SELECT version();")
                version = cur.fetchone()[0]
                print(f"✅ 연결 성공!")
                print(f"PostgreSQL 버전: {version}")
                
                # 데이터베이스 목록 확인
                cur.execute("SELECT datname FROM pg_database WHERE datistemplate = false;")
                databases = [row[0] for row in cur.fetchall()]
                print(f"사용 가능한 데이터베이스: {databases}")
                
            conn.close()
            return config
            
        except Exception as e:
            print(f"❌ 연결 실패: {e}")
            continue
    
    print("❌ 모든 연결 시도 실패")
    return None

if __name__ == "__main__":
    working_config = test_postgres_connection()
    if working_config:
        print(f"\n🎉 사용할 설정: {working_config}")
    else:
        print("\n💥 PostgreSQL 연결 불가")
        sys.exit(1)