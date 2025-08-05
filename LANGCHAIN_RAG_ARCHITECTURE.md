# LangChain + RAG 파이프라인 및 Agent 구조 분석

## 1. 전체 아키텍처 개요

### 서비스 레이어 구조
```
Web Browser ↔ Spring Boot (8080) ↔ LangChain Service (8003)
                                        ↓
                              ┌─────────┴─────────┐
                              ▼                   ▼
                    PgVector (5435)    PostgreSQL (5432)
                    (임베딩/요약)        (전체 내용)
                              ▲
                              │
                         Redis (6379)
                       (가격 캐시)
```

### 핵심 컴포넌트
- **FastAPI 서비스** (`langchain_service/main.py`): 8003 포트에서 LangChain + RAG 서비스 제공
- **Custom Crypto Agent** (`services/custom_crypto_agent.py`): LangChain 우회 커스텀 에이전트
- **Dual Database Service** (`services/dual_db_service.py`): PgVector + PostgreSQL 이중 DB 관리
- **Vector Service** (`services/vector_service.py`): 벡터 검색 추상화 레이어
- **News Pipeline** (`news_pipeline.py`): 뉴스 수집/처리/저장 파이프라인

## 2. RAG 파이프라인 플로우

### 데이터 수집 및 처리 플로우
```
뉴스 수집 → 전처리 → 요약 생성 → 임베딩 생성 → 이중 DB 저장
    ↓           ↓          ↓           ↓             ↓
RSS/API  →  텍스트정리  → OpenAI  → text-ada-002 → PgVector+PostgreSQL
```

### 검색 및 응답 플로우
```
사용자 질문 → Intent 분류 → 벡터 검색 → 컨텍스트 구성 → 응답 생성
     ↓           ↓            ↓            ↓           ↓
  텍스트입력 → Semantic분류 → 유사도검색 → RAG컨텍스트 → Custom Agent
```

### 주요 파이프라인 단계

#### 1단계: 뉴스 수집 (`NewsCollector`)
- RSS 피드 및 웹 스크래핑
- NewsData.io API 연동 (선택적)
- Redis 캐싱 지원
- 중복 제거 및 필터링

#### 2단계: 전처리 (`NewsPreprocessor`) 
- 텍스트 정제 및 구조화
- OpenAI GPT-3.5-turbo 요약 생성
- 키워드 추출 및 감정 분석
- 메타데이터 생성

#### 3단계: 벡터화 (`DualDatabaseService`)
- OpenAI text-embedding-ada-002 (1536차원)
- 제목 + 요약 결합으로 임베딩 생성
- PgVector ivfflat 인덱스 활용

#### 4단계: 이중 저장
- **PgVector DB**: 요약 + 임베딩 (벡터 검색용)
- **PostgreSQL DB**: 전체 본문 (상세 내용 조회용)

## 3. Agent 구조와 도구 시스템

### Custom Crypto Agent 아키텍처

#### Intent 분류 시스템
```python
# Semantic Embedding 기반 분류
intent_examples = {
    'news_sentiment': ['비트코인 최신뉴스', '암호화폐 소식'],
    'price_lookup': ['비트코인 가격', 'BTC 시세'],
    'historical_data': ['어제 가격', '과거 데이터'],
    'technical_analysis': ['차트 분석', 'RSI 지표'],
    'casual_chat': ['안녕하세요', '감사합니다']
}
```

#### 도구 시스템 (6개 도구)
1. **CryptoNewsSearchTool**: 벡터 유사도 기반 뉴스 검색
2. **LatestNewsLookupTool**: 시간순 최신 뉴스 조회
3. **DatabaseStatsTool**: DB 통계 및 상태 정보
4. **CryptoPriceChecker**: 개별 암호화폐 실시간 가격
5. **MultiCoinPriceChecker**: 다중 코인 가격 동시 조회
6. **CoinMarketCapTool**: 시가총액 기반 순위 정보

#### Agent 처리 방식
```python
async def process_message(self, message: str, session_id: str, use_rag: bool = True):
    # 1단계: Semantic Intent 분류
    intent_result = await self.classify_intent_semantic(message)
    
    # 2단계: Intent별 직접 도구 호출 (LangChain 우회)
    response = await self._process_by_intent(intent_result['intent'], message, session_id)
    
    # 3단계: ChatGPT 스타일 응답 고급화
    enhanced_response = self._enhance_news_response(response, message)
```

### Intent별 처리 로직

#### News Sentiment Intent
- `CryptoNewsSearchTool` 직접 호출
- 벡터 유사도 기반 관련 뉴스 검색
- OpenAI GPT-3.5로 ChatGPT 스타일 재구성

#### Price Lookup Intent
- `CryptoPriceChecker` 직접 호출
- Redis 캐시 우선, API 폴백 방식
- 실시간 업비트 거래소 데이터

#### Technical Analysis Intent
- `UpbitChartGenerator` 활용한 전문 차트 생성
- Plotly 기반 인터랙티브 차트
- RSI, MACD, 이동평균 등 기술 지표 포함

## 4. 데이터베이스 아키텍처

### 이중 데이터베이스 설계

#### PgVector Database (포트 5435)
```sql
-- 요약 및 벡터 저장
CREATE TABLE crypto_news (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    summary TEXT,
    url TEXT UNIQUE NOT NULL,
    embedding vector(1536),  -- OpenAI 임베딩
    published_date TIMESTAMP,
    keywords TEXT[],
    sentiment VARCHAR(20)
);

-- IVFFlat 벡터 인덱스
CREATE INDEX idx_news_embedding 
ON crypto_news 
USING ivfflat (embedding vector_cosine_ops) 
WITH (lists = 100);
```

#### PostgreSQL Database (포트 5432)
```sql
-- 전체 본문 저장
CREATE TABLE crypto_news_content (
    id SERIAL PRIMARY KEY,
    url TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    content TEXT,  -- 전체 기사 본문
    raw_html TEXT,
    published_date TIMESTAMP,
    source TEXT
);
```

#### 시장 데이터 테이블 (PgVector)
```sql
-- 캔들 데이터
CREATE TABLE candle_data (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20),
    timestamp TIMESTAMP,
    open_price DECIMAL,
    high_price DECIMAL,
    low_price DECIMAL,
    close_price DECIMAL,
    volume DECIMAL
);

-- 기술적 지표
CREATE TABLE technical_indicators (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20),
    timestamp TIMESTAMP,
    rsi DECIMAL,
    macd DECIMAL,
    signal_line DECIMAL,
    sma_20 DECIMAL,
    sma_50 DECIMAL,
    bollinger_upper DECIMAL,
    bollinger_lower DECIMAL
);
```

### 벡터 검색 최적화
- **코사인 유사도**: `1 - (embedding <=> query_embedding)`
- **임계값 필터링**: similarity_threshold > 0.2
- **IVFFlat 인덱스**: 100개 클러스터로 검색 속도 최적화

## 5. 뉴스 수집 및 처리 파이프라인

### News Pipeline 워크플로우

#### 수집 단계 (`NewsCollector`)
```python
def collect_all_news(self, hours_back: int = 24):
    raw_articles = []
    
    # RSS 피드 수집
    rss_sources = [
        'https://cointelegraph.com/rss',
        'https://bitcoinmagazine.com/feed'
    ]
    
    # NewsData.io API 수집 (선택적)
    if self.newsdata_api_key:
        api_articles = self.fetch_from_newsdata_api()
        raw_articles.extend(api_articles)
    
    return raw_articles
```

#### 전처리 단계 (`NewsPreprocessor`)
```python
def preprocess_article(self, raw_data):
    # 1. 텍스트 정제
    cleaned_content = self.clean_text(raw_data['content'])
    
    # 2. OpenAI 요약 생성
    summary = self.generate_summary(cleaned_content)
    
    # 3. 키워드 추출
    keywords = self.extract_keywords(cleaned_content)
    
    # 4. 감정 분석
    sentiment = self.analyze_sentiment(cleaned_content)
    
    return ProcessedArticle(
        title=raw_data['title'],
        content=cleaned_content,
        summary=summary,
        keywords=keywords,
        sentiment=sentiment
    )
```

#### 저장 단계 (`DualDatabaseService`)
```python
def insert_news_article(self, article_data):
    # 1. 임베딩 생성
    embedding_text = f"{article_data['title']} {article_data['summary']}"
    embedding = self.generate_embedding(embedding_text)
    
    # 2. PgVector에 요약 저장
    with self.get_pgvector_connection() as conn:
        cur.execute("""
            INSERT INTO crypto_news 
            (title, summary, url, embedding, published_date)
            VALUES (%s, %s, %s, %s::vector, %s)
        """, (title, summary, url, embedding, published_date))
    
    # 3. PostgreSQL에 본문 저장
    with self.get_postgres_connection() as conn:
        cur.execute("""
            INSERT INTO crypto_news_content 
            (url, title, content, published_date)
            VALUES (%s, %s, %s, %s)
        """, (url, title, content, published_date))
```

## 6. 주요 컴포넌트 간 상호작용

### FastAPI 서비스 레이어
```python
# langchain_service/main.py
@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    # Custom Crypto Agent로 메시지 처리
    response_data = await chatbot_agent.process_message(
        message=request.message,
        session_id=request.session_id,
        use_rag=request.use_rag
    )
    return ChatResponse(**response_data)
```

### Vector Service 추상화
```python
# services/vector_service.py
async def vector_search(self, query: str, limit: int = 5):
    # DualDatabaseService 연동
    dual_db = DualDatabaseService()
    search_results = dual_db.search_similar_articles(
        query=query, 
        limit=limit, 
        similarity_threshold=0.2
    )
    return search_results
```

### 도구 간 협업
```python
# 뉴스 도구: 벡터 검색 → DB 직접 접근
def _run(self, query: str):
    conn = psycopg2.connect(**db_params)
    cur.execute("""
        SELECT title, summary, url, 
               1 - (embedding <=> %s::vector) as similarity
        FROM crypto_news 
        WHERE 1 - (embedding <=> %s::vector) > %s
        ORDER BY similarity DESC LIMIT %s
    """, (query_embedding, query_embedding, threshold, limit))
```

## 7. 실시간 데이터 처리 흐름

### 가격 데이터 캐싱 시스템
```python
# Redis 기반 실시간 가격 캐싱
class RedisPriceService:
    def get_price(self, coin_symbol: str):
        # 1. Redis 캐시 확인
        cached_data = self.redis_client.get(f"price:{coin_symbol}")
        
        if cached_data:
            return json.loads(cached_data)
        
        # 2. 업비트 API 호출
        fresh_data = self.fetch_from_upbit(coin_symbol)
        
        # 3. Redis 캐시 저장 (TTL: 30초)
        self.redis_client.setex(
            f"price:{coin_symbol}", 
            30, 
            json.dumps(fresh_data)
        )
        
        return fresh_data
```

### 차트 생성 시스템
```python
# 실시간 차트 생성
class UpbitChartGenerator:
    def generate_comprehensive_chart(self, market: str, days: int):
        # 1. 업비트 캔들 데이터 수집
        candle_data = self.get_candle_data(market, days)
        
        # 2. 기술 지표 계산
        df['ma5'] = df['close'].rolling(5).mean()
        df['ma20'] = df['close'].rolling(20).mean()
        df['rsi'] = self.calculate_rsi(df['close'])
        
        # 3. Plotly 인터랙티브 차트 생성
        fig = self.create_plotly_chart(df)
        
        # 4. Base64 이미지로 변환
        return self.fig_to_base64(fig)
```

### 증분 업데이트 시스템
```python
# 파이프라인 증분 업데이트
def run_incremental_update(self, hours_back: int = 6):
    # 최근 N시간 뉴스만 수집
    recent_articles = self.collector.collect_all_news(hours_back)
    
    # 중복 제거 (URL 기준)
    new_articles = self.filter_duplicates(recent_articles)
    
    # 처리 및 저장
    return self.process_and_store(new_articles)
```

## 8. 성능 최적화 전략

### 벡터 검색 최적화
- **IVFFlat 인덱스**: 대용량 벡터 데이터 고속 검색
- **유사도 임계값**: 관련성 낮은 결과 사전 필터링
- **임베딩 캐싱**: 동일 쿼리 임베딩 재사용

### 데이터 액세스 최적화
- **이중 DB 구조**: 검색용(PgVector) + 내용용(PostgreSQL) 분리
- **Redis 캐싱**: 실시간 가격 데이터 30초 TTL
- **비동기 처리**: FastAPI + asyncio 기반 동시 처리

### Agent 응답 최적화
- **LangChain 우회**: 직접 도구 호출로 지연시간 최소화
- **Intent 분류**: Semantic embedding으로 정확도 향상
- **응답 후처리**: OpenAI GPT-3.5로 ChatGPT 수준 응답 생성

## 9. API 엔드포인트 및 인터페이스

### 주요 엔드포인트
- `POST /chat`: AI 채팅 처리 (메인 엔드포인트)
- `GET /health`: 서비스 상태 확인
- `POST /pipeline/run`: 뉴스 파이프라인 실행
- `POST /news/search`: 벡터 기반 뉴스 검색
- `GET /tools`: 사용 가능한 도구 목록

### 데이터 플로우 요약
```
사용자 입력 → FastAPI → Custom Crypto Agent → Intent 분류 
    ↓
도구 선택 → 벡터 검색/API 호출 → 결과 통합 → GPT 응답 생성
    ↓
JSON 응답 → Spring Boot → 웹 인터페이스
```

## 10. 현재 데이터베이스 상태

### PgVector Database (포트 5435)
- `crypto_news`: 5 rows - 뉴스 기사 벡터 임베딩
- `candle_data`: 89,117 rows - 암호화폐 캔들/OHLC 데이터
- `technical_indicators`: 1,067,128 rows - 기술적 분석 지표
- `collection_progress`: 40 rows - 파이프라인 실행 추적

### PostgreSQL Database (포트 5432)
- `crypto_news_content`: 34 rows - 전체 뉴스 기사 본문

## 11. 핵심 기술 스택

### AI/ML 스택
- **OpenAI GPT-3.5-turbo**: 요약 생성 및 응답 후처리
- **OpenAI text-embedding-ada-002**: 1536차원 벡터 임베딩
- **Semantic Similarity**: 코사인 유사도 기반 검색

### 데이터베이스 스택
- **PostgreSQL + pgvector**: 벡터 검색 데이터베이스
- **PostgreSQL**: 관계형 데이터 저장
- **Redis**: 실시간 데이터 캐싱

### 서비스 스택
- **FastAPI**: 비동기 웹 서비스
- **LangChain Tools**: 도구 추상화 (부분 활용)
- **Plotly + Kaleido**: 실시간 차트 생성
- **Upbit API**: 암호화폐 시장 데이터

이 아키텍처는 **생산용 LangChain + RAG 시스템**의 모범 사례를 보여주며, 높은 성능과 정확도를 위해 벡터 데이터베이스, 실시간 캐싱, 커스텀 에이전트 등의 고급 기법들을 종합적으로 활용하고 있습니다.