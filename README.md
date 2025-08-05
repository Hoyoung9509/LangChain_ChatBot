# 🤖 비트코인 챗봇 - Spring Boot + LangChain

Spring Boot와 LangChain을 활용한 실시간 암호화폐 정보 제공 챗봇 서비스입니다.

## 🌟 주요 기능

### 💰 실시간 암호화폐 가격 조회
- 업비트 거래소 실시간 가격 정보
- 24시간 변동률, 최고가/최저가, 거래량
- 주요 암호화폐 다중 조회 지원

### 📰 AI 기반 뉴스 검색
- 벡터 유사도 기반 뉴스 검색
- RAG (Retrieval-Augmented Generation) 활용
- PostgreSQL + pgvector를 통한 임베딩 저장

### 🤖 LangChain 에이전트
- 다중 도구(Tool) 기반 AI 에이전트
- 세션별 대화 메모리 관리
- OpenAI GPT-3.5-turbo 모델 활용

### 🌐 웹 인터페이스
- 반응형 웹 채팅 인터페이스
- 실시간 타이핑 인디케이터
- 디버그 모드 지원

## 🏗️ 시스템 아키텍처

```
┌─────────────────┐    HTTP/REST    ┌──────────────────┐
│  웹 브라우저     │ ←──────────────→ │   Spring Boot    │
│  (Frontend)     │                 │   (Backend)      │
└─────────────────┘                 └──────────────────┘
                                             │
                                             │ HTTP API
                                             ▼
                                    ┌──────────────────┐
                                    │   LangChain      │
                                    │   Service        │
                                    │   (FastAPI)      │
                                    └──────────────────┘
                                             │
                                    ┌────────┴─────────┐
                                    │                  │
                                    ▼                  ▼
                            ┌─────────────┐   ┌─────────────┐
                            │ PostgreSQL  │   │  Upbit API  │
                            │ + pgvector  │   │  (실시간    │
                            │ (뉴스 DB)   │   │   가격)     │
                            └─────────────┘   └─────────────┘
```

## 🚀 빠른 시작

### 1. 사전 요구사항

```bash
# Java 17 이상
java -version

# Python 3.8 이상
python3 --version

# PostgreSQL + pgvector (선택사항)
# 벡터 검색 기능을 사용하려면 필요
```

### 2. 환경 설정

`.env` 파일에서 설정을 확인하고 필요에 따라 수정하세요:

```bash
# OpenAI API 키 설정 (필수)
OPENAI_API_KEY=your_openai_api_key_here

# 데이터베이스 설정 (벡터 검색 사용 시)
DB_HOST=localhost
DB_PORT=5433
DB_NAME=mydb
DB_USER=myuser
DB_PASSWORD=mypassword
```

### 3. 서비스 실행

```bash
# 모든 서비스 통합 실행
chmod +x start_services.sh
./start_services.sh
```

### 4. 서비스 접속

- **웹 인터페이스**: http://localhost:8080
- **Spring Boot API**: http://localhost:8080/api/health
- **LangChain API 문서**: http://localhost:8001/docs
- **서비스 통계**: http://localhost:8001/stats

## 📋 사용 가능한 명령어

### 가격 조회
```
비트코인 가격
이더리움 현재가
BTC ETH XRP 가격 비교
top 5 코인 가격
```

### 뉴스 검색
```
비트코인 최근 뉴스
이더리움 상승 소식
암호화폐 규제 뉴스
최신 뉴스
```

### 시장 정보
```
시가총액 순위
암호화폐 랭킹
데이터베이스 통계
```

## 🛠️ 관리 명령어

### 서비스 상태 확인
```bash
chmod +x check_status.sh
./check_status.sh
```

### 서비스 중지
```bash
chmod +x stop_services.sh
./stop_services.sh
```

### 로그 확인
```bash
# LangChain 서비스 로그
tail -f logs/langchain.log

# Spring Boot 로그
# 콘솔에서 직접 확인 가능
```

## 🔧 개발 모드

### Spring Boot 개별 실행
```bash
cd backend
./gradlew bootRun
```

### LangChain 서비스 개별 실행
```bash
# Python 가상환경 활성화
source venv/bin/activate

# 의존성 설치
pip install -r requirements.txt

# LangChain 서비스 실행
cd langchain_service
python main.py
```

## 📁 프로젝트 구조

```
test2/
├── backend/                 # Spring Boot 애플리케이션
│   ├── src/main/java/
│   │   └── com/crypto/chatbot/
│   │       ├── CryptoChatbotApplication.java
│   │       ├── config/      # 설정 클래스
│   │       ├── controller/  # REST 컨트롤러
│   │       ├── dto/         # 데이터 전송 객체
│   │       └── service/     # 비즈니스 로직
│   ├── src/main/resources/
│   │   ├── application.yml  # Spring Boot 설정
│   │   └── static/
│   │       └── index.html   # 웹 인터페이스
│   └── build.gradle         # Gradle 빌드 설정
├── langchain_service/       # LangChain FastAPI 서비스
│   ├── main.py             # FastAPI 메인 애플리케이션
│   ├── services/           # 핵심 서비스
│   │   ├── chatbot_agent.py
│   │   └── vector_service.py
│   └── tools/              # LangChain 도구들
│       ├── news_tools.py
│       └── price_tools.py
├── .env                    # 환경 설정
├── requirements.txt        # Python 의존성
├── start_services.sh       # 통합 실행 스크립트
├── stop_services.sh        # 서비스 중지 스크립트
├── check_status.sh         # 상태 확인 스크립트
└── README.md              # 이 문서
```

## 🔌 API 엔드포인트

### Spring Boot API (포트 8080)
- `GET /` - 웹 인터페이스
- `GET /api/health` - 서비스 상태 확인
- `POST /api/chat` - 채팅 요청 처리
- `GET /api/info` - 시스템 정보

### LangChain API (포트 8001)
- `GET /` - 서비스 정보
- `GET /health` - 상태 확인
- `POST /chat` - AI 채팅 처리
- `GET /stats` - 서비스 통계
- `GET /tools` - 사용 가능한 도구 목록
- `GET /docs` - Swagger API 문서

## 🚨 문제 해결

### 1. 포트 충돌 시
```bash
# 사용 중인 포트 확인
lsof -i:8080
lsof -i:8001

# 프로세스 종료
kill -9 <PID>
```

### 2. Python 의존성 오류 시
```bash
# 가상환경 재생성
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. OpenAI API 키 오류 시
- `.env` 파일에서 `OPENAI_API_KEY` 확인
- 유효한 OpenAI API 키인지 확인
- API 잔액 확인

### 4. 데이터베이스 연결 오류 시
- PostgreSQL 서버 실행 상태 확인
- `.env` 파일의 데이터베이스 설정 확인
- pgvector 확장 설치 확인

## 📝 라이센스

이 프로젝트는 교육 및 개발 목적으로 만들어졌습니다.

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 지원

문제가 발생하면 다음을 확인해주세요:

1. `./check_status.sh`로 서비스 상태 확인
2. `logs/langchain.log`에서 오류 로그 확인
3. Spring Boot 콘솔에서 오류 메시지 확인

---

**🎉 Happy Coding! 즐거운 개발 되세요!**
