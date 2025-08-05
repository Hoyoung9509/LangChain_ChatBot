-- PostgreSQL 초기화 스크립트
-- pgvector 확장 및 기본 테이블 생성

-- pgvector 확장 생성
CREATE EXTENSION IF NOT EXISTS vector;

-- 크립토 뉴스 테이블 생성
CREATE TABLE IF NOT EXISTS crypto_news (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT,
    source VARCHAR(255),
    published_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    embedding vector(1536)  -- OpenAI text-embedding-ada-002 차원
);

-- 인덱스 생성 (벡터 검색 성능 향상)
CREATE INDEX IF NOT EXISTS crypto_news_embedding_idx 
ON crypto_news USING ivfflat (embedding vector_cosine_ops) 
WITH (lists = 100);

-- 제목과 날짜에 대한 인덱스
CREATE INDEX IF NOT EXISTS crypto_news_title_idx ON crypto_news(title);
CREATE INDEX IF NOT EXISTS crypto_news_created_at_idx ON crypto_news(created_at DESC);
CREATE INDEX IF NOT EXISTS crypto_news_published_date_idx ON crypto_news(published_date DESC);

-- 샘플 데이터 삽입 (임베딩 없이)
INSERT INTO crypto_news (title, content, source, published_date) VALUES
('비트코인, 연말 목표가 10만 달러 돌파 전망', '비트코인이 연말까지 10만 달러를 돌파할 것이라는 전망이 나오고 있다. 전문가들은 기관 투자자들의 지속적인 유입과 ETF 승인 등을 긍정적 요인으로 꼽았다.', '코인데스크', '2024-12-15 10:30:00'),
('이더리움 2.0 업그레이드 완료, 에너지 효율성 99% 개선', '이더리움이 작업증명에서 지분증명으로의 전환을 완료하며 에너지 소비량을 99% 줄였다고 발표했다. 이번 업그레이드로 확장성과 보안성도 크게 향상될 것으로 기대된다.', '이더리움 재단', '2024-12-14 15:45:00'),
('리플, SEC와의 법적 분쟁 최종 합의', '리플이 미국 증권거래위원회(SEC)와의 3년간의 법적 분쟁을 최종 합의했다고 발표했다. XRP의 법적 지위가 명확해지면서 가격 상승이 예상된다.', '블룸버그', '2024-12-13 09:20:00'),
('중앙은행 디지털화폐(CBDC) 시범 운영 확대', '한국은행이 디지털 원화 시범 운영을 확대한다고 발표했다. 소매 결제부터 도매 결제까지 단계적으로 확장할 예정이다.', '연합뉴스', '2024-12-12 14:10:00'),
('암호화폐 규제 법안, 국회 통과 임박', '암호화폐 관련 규제 법안이 국회 통과를 앞두고 있다. 투자자 보호와 시장 안정성을 위한 제도적 기반이 마련될 것으로 보인다.', '디지털타임스', '2024-12-11 11:55:00')
ON CONFLICT DO NOTHING;

-- 성능 통계 업데이트
ANALYZE crypto_news;

COMMIT;
