-- 챗봇 대화 기록 테이블 생성 스크립트
-- PostgreSQL (port 5432) 로컬 데이터베이스용

-- 챗봇 대화 기록 테이블 생성
CREATE TABLE IF NOT EXISTS chat_history (
    id SERIAL PRIMARY KEY,                                  -- PK (자동 증가)
    user_input TEXT NOT NULL,                              -- 사용자 입력 텍스트
    bot_response TEXT NOT NULL,                            -- 챗봇 응답 텍스트
    response_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,     -- 응답 생성 시각
    session_id VARCHAR(255),                               -- 세션 ID (선택적)
    user_id VARCHAR(100),                                  -- 사용자 ID (선택적)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,       -- 레코드 생성 시각
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP        -- 레코드 수정 시각
);

-- 인덱스 생성 (검색 성능 향상)
CREATE INDEX IF NOT EXISTS chat_history_response_time_idx ON chat_history(response_time DESC);
CREATE INDEX IF NOT EXISTS chat_history_session_id_idx ON chat_history(session_id);
CREATE INDEX IF NOT EXISTS chat_history_user_id_idx ON chat_history(user_id);
CREATE INDEX IF NOT EXISTS chat_history_created_at_idx ON chat_history(created_at DESC);

-- 테이블 코멘트 추가
COMMENT ON TABLE chat_history IS '챗봇 대화 기록을 저장하는 테이블';
COMMENT ON COLUMN chat_history.id IS '기본키 (자동 증가)';
COMMENT ON COLUMN chat_history.user_input IS '사용자가 입력한 텍스트';
COMMENT ON COLUMN chat_history.bot_response IS '챗봇이 생성한 응답 텍스트';
COMMENT ON COLUMN chat_history.response_time IS '챗봇 응답이 생성된 시각';
COMMENT ON COLUMN chat_history.session_id IS '대화 세션 식별자';
COMMENT ON COLUMN chat_history.user_id IS '사용자 식별자';
COMMENT ON COLUMN chat_history.created_at IS '레코드 생성 시각';
COMMENT ON COLUMN chat_history.updated_at IS '레코드 최종 수정 시각';

-- 샘플 데이터 삽입 (테스트용)
INSERT INTO chat_history (user_input, bot_response, session_id, user_id) VALUES
('비트코인 가격이 얼마야?', '현재 비트코인 가격은 $95,340입니다. 전일 대비 2.3% 상승했습니다.', 'session_001', 'user_001'),
('최신 암호화폐 뉴스 알려줘', '최근 비트코인이 연말 목표가인 10만 달러 돌파를 앞두고 있다는 전망이 나오고 있습니다. 기관 투자자들의 지속적인 유입이 주요 원동력으로 분석됩니다.', 'session_001', 'user_001'),
('이더리움은 어때?', '이더리움은 현재 $3,542로 거래되고 있으며, 2.0 업그레이드 완료로 에너지 효율성이 99% 개선되었습니다.', 'session_002', 'user_002'),
('고마워', '도움이 되어서 기쁩니다! 암호화폐 관련 궁금한 점이 있으시면 언제든 물어보세요.', 'session_001', 'user_001')
ON CONFLICT DO NOTHING;

-- 성능 통계 업데이트
ANALYZE chat_history;

-- 테이블 생성 확인 쿼리
SELECT 
    table_name,
    column_name,
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns 
WHERE table_name = 'chat_history' 
ORDER BY ordinal_position;

COMMIT;