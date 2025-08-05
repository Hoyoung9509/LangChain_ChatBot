# 시스템 아키텍처 문서

## 1. 전체 시스템 개요

### 1.1 시스템 구조도

```mermaid
graph TB
    subgraph "Client Layer"
        Web[Web Browser]
    end
    
    subgraph "Application Layer"
        SB[Spring Boot<br/>:8080]
        LS[LangChain Service<br/>:8001-8002]
    end
    
    subgraph "Data Layer"
        PGV[(PgVector DB<br/>:5435)]
        PG[(PostgreSQL DB<br/>:5432)]
        Redis[(Redis Cache<br/>:6379)]
    end
    
    subgraph "External APIs"
        OpenAI[OpenAI API]
        Upbit[Upbit API]
        NewsAPI[NewsData.io API]
    end
    
    subgraph "Container Layer"
        Docker[Docker Compose<br/>PostgreSQL + Redis]
    end
    
    Web --> SB
    SB --> LS
    LS --> PGV
    LS --> PG
    LS --> Redis
    LS --> OpenAI
    LS --> Upbit
    LS --> NewsAPI
    Docker --> PGV
    Docker --> Redis
```

### 1.2 핵심 아키텍처 패턴

- **마이크로서비스 아키텍처**: Spring Boot (웹/API) + LangChain (AI 처리) 분리
- **이중 데이터베이스**: PgVector (검색) + PostgreSQL (저장) 분리
- **RAG (Retrieval-Augmented Generation)**: 벡터 검색 + LLM 생성
- **다층 캐싱**: Redis + 메모리 캐시로 성능 최적화
- **이벤트 기반 처리**: 비동기 뉴스 파이프라인

## 2. 기술 스택

### 2.1 프론트엔드
```yaml
기술 스택:
  - HTML5 + CSS3 + JavaScript ES6+
  - Thymeleaf 템플릿 엔진
  - 반응형 웹 디자인
  - Fetch API를 통한 RESTful 통신
```

### 2.2 백엔드 (Spring Boot)
```yaml
언어: Java 17
프레임워크: Spring Boot 2.7+
빌드 도구: Gradle
주요 의존성:
  - Spring Web: RESTful API
  - Spring WebSocket: 실시간 통신
  - Spring Data JPA: 데이터 액세스
  - PostgreSQL Driver: 데이터베이스 연결
  - Thymeleaf: 뷰 템플릿
```

### 2.3 AI 서비스 (LangChain)
```yaml
언어: Python 3.13
프레임워크: FastAPI + LangChain
주요 라이브러리:
  - langchain: AI 에이전트 프레임워크
  - openai: GPT-3.5-turbo, text-embedding-ada-002
  - psycopg2: PostgreSQL 연결
  - redis: 캐시 저장소
  - plotly + kaleido: 차트 생성
  - requests: HTTP 클라이언트
  - pandas + numpy: 데이터 처리
```

### 2.4 데이터베이스
```yaml
벡터 데이터베이스:
  - PostgreSQL + pgvector 확장
  - 포트: 5435
  - 용도: 임베딩 벡터 검색

관계형 데이터베이스:
  - PostgreSQL
  - 포트: 5432  
  - 용도: 전체 뉴스 본문 저장

캐시 저장소:
  - Redis
  - 포트: 6379
  - 용도: 실시간 가격 캐싱
```

### 2.5 외부 API
```yaml
AI 서비스:
  - OpenAI GPT-3.5-turbo: 텍스트 생성/요약
  - OpenAI text-embedding-ada-002: 벡터 임베딩

암호화폐 데이터:
  - Upbit API: 실시간 가격/차트 데이터
  - CoinMarketCap API: 시가총액 정보

뉴스 데이터:
  - NewsData.io API: 암호화폐 뉴스
  - RSS 피드: Cointelegraph, Bitcoin Magazine
```

## 3. 서비스별 상세 구조

### 3.1 Spring Boot 애플리케이션 (포트 8080)

```
backend/src/main/java/com/crypto/chatbot/
├── controller/
│   ├── ChatController.java          # 채팅 API 엔드포인트
│   ├── HealthController.java        # 헬스체크 API  
│   └── LoggingController.java       # 로깅 페이지
├── service/
│   ├── ChatService.java            # LangChain 서비스 연동
│   └── NewsPipelineService.java     # 뉴스 파이프라인 관리
├── config/
│   └── WebConfig.java              # 웹 설정
└── ChatbotApplication.java         # 메인 애플리케이션

resources/
├── static/
│   └── index.html                   # 메인 웹 인터페이스
├── templates/
│   └── logs.html                    # 로깅 모니터 페이지
└── application.yml                  # 설정 파일
```

#### 주요 API 엔드포인트
```yaml
GET /:
  description: 메인 웹 인터페이스
  
POST /api/chat:
  description: AI 채팅 처리
  request: { message, session_id, use_rag }
  response: { message, data_sources, intent, confidence_score }
  
GET /api/health:
  description: 시스템 상태 확인
  response: { status, langchain_service, timestamp }
  
GET /logs:
  description: 로깅 모니터 페이지
```

### 3.2 LangChain FastAPI 서비스 (포트 8001-8002)

```
langchain_service/
├── main.py                          # FastAPI 애플리케이션 진입점
├── services/
│   ├── custom_crypto_agent.py       # 커스텀 AI 에이전트
│   ├── vector_service.py            # 벡터 검색 서비스
│   ├── dual_db_service.py           # 이중 DB 관리
│   ├── upbit_chart_generator.py     # 차트 생성 서비스
│   ├── news_collector.py            # 뉴스 수집기
│   ├── news_preprocessor.py         # 뉴스 전처리기
│   └── redis_price_service.py       # 가격 캐시 서비스
├── tools/
│   ├── news_tools.py                # 뉴스 검색 도구
│   ├── price_tools.py               # 가격 조회 도구
│   └── advanced_news_analyzer.py    # 고급 뉴스 분석
├── core/
│   └── config.py                    # 설정 관리
└── news_pipeline.py                 # 뉴스 파이프라인
```

#### 주요 API 엔드포인트
```yaml
POST /chat:
  description: AI 채팅 처리 (메인)
  
GET /health:
  description: 서비스 상태 확인
  
GET /stats:
  description: 서비스 통계 정보
  
GET /tools:
  description: 사용 가능한 도구 목록
  
POST /pipeline/run:
  description: 뉴스 파이프라인 실행
  
POST /news/search:
  description: 벡터 기반 뉴스 검색
  
GET /news/recent:
  description: 최근 뉴스 조회
```

### 3.3 데이터베이스 구조

#### PgVector 데이터베이스 (포트 5435)
```sql
-- 뉴스 벡터 검색용
CREATE TABLE crypto_news (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    summary TEXT,
    url TEXT UNIQUE NOT NULL,
    embedding vector(1536),           -- OpenAI 임베딩
    published_date TIMESTAMP,
    keywords TEXT[],
    sentiment VARCHAR(20),
    source TEXT
);

-- IVFFlat 벡터 인덱스 (성능 최적화)
CREATE INDEX idx_crypto_news_embedding 
ON crypto_news 
USING ivfflat (embedding vector_cosine_ops) 
WITH (lists = 100);

-- 시장 데이터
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

-- 파이프라인 실행 추적
CREATE TABLE collection_progress (
    id SERIAL PRIMARY KEY,
    pipeline_type VARCHAR(50),
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    articles_collected INTEGER,
    articles_processed INTEGER,
    status VARCHAR(20)
);
```

#### PostgreSQL 데이터베이스 (포트 5432)
```sql
-- 전체 뉴스 본문 저장
CREATE TABLE crypto_news_content (
    id SERIAL PRIMARY KEY,
    url TEXT UNIQUE NOT NULL,           -- PgVector와 연결 키
    title TEXT NOT NULL,
    content TEXT,                       -- 전체 기사 본문
    raw_html TEXT,                      -- 원본 HTML
    published_date TIMESTAMP,
    source TEXT,
    author TEXT,
    tags TEXT[]
);

-- 인덱스 최적화
CREATE INDEX idx_news_content_url ON crypto_news_content(url);
CREATE INDEX idx_news_content_date ON crypto_news_content(published_date DESC);
```

#### Redis 캐시 구조 (포트 6379)
```yaml
키 패턴:
  price:BTC: "실시간 BTC 가격 (TTL: 30초)"
  price:ETH: "실시간 ETH 가격 (TTL: 30초)"
  chart_data:KRW-BTC:daily: "일봉 차트 데이터 (TTL: 300초)"
  news_cache:latest: "최신 뉴스 캐시 (TTL: 600초)"
  
데이터 형식:
  {
    "price": 45000000,
    "change_24h": 2.5,
    "volume": 1000.5,
    "timestamp": "2025-07-30T10:00:00Z"
  }
```

## 4. 데이터 플로우

### 4.1 사용자 요청 처리 시퀀스

```mermaid
sequenceDiagram
    participant User as 사용자
    participant Web as 웹 브라우저
    participant SB as Spring Boot
    participant LS as LangChain 서비스
    participant Agent as Custom Agent
    participant PGV as PgVector DB
    participant OpenAI as OpenAI API
    
    User->>Web: 메시지 입력
    Web->>SB: POST /api/chat
    SB->>LS: POST /chat
    LS->>Agent: process_message()
    Agent->>Agent: classify_intent()
    
    alt 뉴스 질문인 경우
        Agent->>PGV: 벡터 유사도 검색
        PGV-->>Agent: 관련 뉴스 반환
        Agent->>OpenAI: 응답 생성 요청
        OpenAI-->>Agent: ChatGPT 스타일 응답
    else 가격 질문인 경우
        Agent->>Redis: 캐시 확인
        alt 캐시 히트
            Redis-->>Agent: 캐시된 가격
        else 캐시 미스
            Agent->>Upbit: API 호출
            Upbit-->>Agent: 실시간 가격
            Agent->>Redis: 캐시 저장
        end
    end
    
    Agent-->>LS: 최종 응답
    LS-->>SB: JSON 응답
    SB-->>Web: HTTP 응답
    Web-->>User: 결과 표시
```

### 4.2 뉴스 수집 및 RAG 파이프라인

```mermaid
flowchart TD
    A[뉴스 수집 시작] --> B[RSS 피드 수집]
    B --> C[NewsData.io API 호출]
    C --> D[중복 제거]
    D --> E[텍스트 전처리]
    E --> F[OpenAI 요약 생성]
    F --> G[임베딩 벡터 생성]
    G --> H{이중 저장}
    H --> I[PgVector: 요약+임베딩]
    H --> J[PostgreSQL: 전체 본문]
    I --> K[벡터 인덱스 업데이트]
    J --> L[파이프라인 완료]
    K --> L
    
    style A fill:#e1f5fe
    style L fill:#c8e6c9
    style H fill:#fff3e0
```

### 4.3 실시간 차트 생성 프로세스

```mermaid
flowchart LR
    A[차트 요청] --> B[Upbit API 호출]
    B --> C[OHLC 데이터 수집]
    C --> D[기술적 지표 계산]
    D --> E[이동평균선<br/>5,20,60,120일]
    D --> F[RSI 계산]
    D --> G[MACD 계산]
    E --> H[Plotly 차트 생성]
    F --> H
    G --> H
    H --> I[PNG 이미지 변환]
    I --> J[Base64 인코딩]
    J --> K[웹 응답 전송]
    
    style A fill:#e3f2fd
    style K fill:#e8f5e8
```

## 5. 핵심 기능별 아키텍처

### 5.1 RAG 기반 뉴스 검색

```yaml
구성 요소:
  임베딩 모델: OpenAI text-embedding-ada-002 (1536차원)
  벡터 데이터베이스: PostgreSQL + pgvector
  유사도 계산: 코사인 유사도
  검색 최적화: IVFFlat 인덱스 (100개 클러스터)
  
검색 프로세스:
  1. 사용자 쿼리 임베딩 생성
  2. 코사인 유사도 계산 (threshold > 0.2)
  3. 상위 5개 결과 반환
  4. OpenAI GPT-3.5로 응답 재구성
  
성능 최적화:
  - 임베딩 캐싱
  - 벡터 인덱스 최적화
  - 배치 처리
```

### 5.2 실시간 가격 조회 시스템

```yaml
다층 캐싱 전략:
  L1 Cache: 애플리케이션 메모리 (TTL: 10초)
  L2 Cache: Redis (TTL: 30초)  
  L3 Source: Upbit API (실시간)
  
데이터 소스:
  - Upbit 실시간 API
  - CoinMarketCap API (백업)
  
지원 암호화폐:
  - BTC, ETH, XRP, ADA, DOT, LINK
  - KRW 원화 기준 가격
  
업데이트 주기:
  - 실시간: 웹소켓 (계획)
  - Polling: 30초 간격
```

### 5.3 Plotly 차트 생성

```yaml
차트 유형:
  - 캔들스틱 차트 (OHLC)
  - 이동평균선 (5, 20, 60, 120일)
  - RSI 지표 (14일 기준)
  - MACD 지표 (12, 26, 9)
  - 거래량 히스토그램
  
기술적 지표:
  MA5: 5일 단순이동평균
  MA20: 20일 단순이동평균  
  MA60: 60일 단순이동평균
  MA120: 120일 단순이동평균
  RSI: 상대강도지수 (과매수/과매도)
  MACD: 이동평균수렴확산 (추세)
  
출력 형식:
  - PNG 이미지 (1400x1200)
  - Base64 인코딩
  - 웹 인터페이스 임베딩
```

### 5.4 다국어 지원 시스템

```yaml
지원 언어: 한국어 (기본), 영어
세션 관리: 메모리 기반 세션별 언어 설정
언어 변경: "아니 한글말고 영어로 대답해줘" 정확한 문장 매칭

응답 템플릿:
  한국어:
    - "다음은 오늘 기준(2025년 07월 30일) 최신 비트코인 관련 주요 뉴스 요약입니다:"
    - "📰 주요 최신 뉴스"
    - "📈 시장 동향 & 인사이트"
    
  영어:
    - "Here's a summary of the latest Bitcoin-related news as of July 30, 2025:"
    - "📰 Latest News Headlines" 
    - "📈 Market Trends & Insights"
```

## 6. 성능 및 확장성

### 6.1 성능 최적화 전략

```yaml
데이터베이스 최적화:
  - 벡터 인덱스: IVFFlat (검색 속도 10배 향상)
  - 연결 풀링: HikariCP (Spring Boot)
  - 쿼리 최적화: 인덱스 기반 검색
  
캐싱 전략:
  - Redis: 실시간 데이터 (TTL 30초)
  - 메모리 캐시: 자주 사용되는 데이터
  - CDN: 정적 리소스 (계획)
  
비동기 처리:
  - FastAPI: async/await 기반
  - 뉴스 파이프라인: 백그라운드 작업
  - 배치 처리: 대용량 데이터 처리
```

### 6.2 확장성 고려사항

```yaml
수평 확장:
  - LangChain 서비스: 로드밸런서 + 다중 인스턴스
  - 데이터베이스: 읽기 복제본 추가
  - Redis: 클러스터 모드
  
수직 확장:
  - GPU 서버: 임베딩 생성 가속화
  - 메모리 증설: 캐시 용량 확대
  - SSD: 데이터베이스 I/O 성능 향상
  
모니터링:
  - 애플리케이션 메트릭
  - 데이터베이스 성능
  - API 응답 시간
```

## 7. 배포 및 인프라

### 7.1 Docker 컨테이너 구성

```yaml
# docker/docker-compose.yml
services:
  postgres-pgvector:
    image: pgvector/pgvector:pg17
    ports: ["5435:5432"]
    volumes: ["pgvector_data:/var/lib/postgresql/data"]
    environment:
      POSTGRES_DB: mydb
      POSTGRES_USER: myuser  
      POSTGRES_PASSWORD: mypassword
      
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
    volumes: ["redis_data:/data"]
    command: redis-server --appendonly yes
    
volumes:
  pgvector_data:
  redis_data:
```

### 7.2 로컬 개발 환경

```yaml
시작 순서:
  1. Docker 서비스 시작: docker-compose up -d
  2. LangChain 서비스: python langchain_service/main.py
  3. Spring Boot 애플리케이션: ./gradlew bootRun
  4. 웹 접속: http://localhost:8080
  
환경 변수:
  - OPENAI_API_KEY: OpenAI API 키 (필수)
  - NEWSDATA_API_KEY: NewsData.io API 키 (선택)
  - DB_HOST: 데이터베이스 호스트
  - REDIS_HOST: Redis 호스트
```

### 7.3 서비스 의존성

```mermaid
graph TD
    A[Docker Compose] --> B[PostgreSQL + pgvector]
    A --> C[Redis]
    B --> D[LangChain Service]
    C --> D
    D --> E[Spring Boot]
    E --> F[Web Interface]
    
    G[OpenAI API] --> D
    H[Upbit API] --> D
    I[NewsData.io API] --> D
    
    style A fill:#e1f5fe
    style F fill:#c8e6c9
```

## 8. 보안 및 모니터링

### 8.1 보안 고려사항

```yaml
API 키 관리:
  - 환경 변수 저장
  - .env 파일 (개발용)
  - 운영 환경: 시크릿 관리 시스템
  
데이터베이스 보안:
  - 강력한 패스워드
  - 네트워크 격리
  - SSL/TLS 연결
  
애플리케이션 보안:
  - CORS 설정
  - 입력 검증
  - SQL 인젝션 방지
```

### 8.2 모니터링 및 로깅

```yaml
로깅 시스템:
  - Spring Boot: Logback + SLF4J
  - LangChain: Python logging
  - 구조화된 로그 (JSON)
  
모니터링 지표:
  - API 응답 시간
  - 데이터베이스 연결 상태  
  - 메모리/CPU 사용률
  - 외부 API 호출 성공률
  
알림 시스템:
  - 서비스 다운 감지
  - 오류율 임계값 초과
  - 리소스 사용량 경고
```

## 9. 개발 가이드라인

### 9.1 코드 구조 규칙

```yaml
Spring Boot:
  - Controller: RESTful API 엔드포인트
  - Service: 비즈니스 로직
  - Configuration: 설정 클래스
  
LangChain Service:
  - services/: 핵심 비즈니스 로직
  - tools/: LangChain 도구 구현
  - core/: 공통 설정 및 유틸리티
  
명명 규칙:
  - Java: CamelCase (클래스), camelCase (메서드)
  - Python: snake_case (함수), PascalCase (클래스)
```

### 9.2 테스트 전략

```yaml
단위 테스트:
  - Spring Boot: JUnit 5 + Mockito
  - Python: pytest + unittest.mock
  
통합 테스트:
  - API 엔드포인트 테스트
  - 데이터베이스 연동 테스트
  - 외부 API 모킹
  
성능 테스트:
  - 벡터 검색 성능
  - 동시 사용자 처리
  - 메모리 사용량 프로파일링
```

이 시스템 아키텍처는 확장 가능하고 유지보수가 용이한 현대적인 AI 기반 웹 애플리케이션의 모범 사례를 따르고 있으며, 실제 운영 환경에서 안정적으로 동작할 수 있도록 설계되었습니다.