

# 🚀 Upbit WebSocket + Redis 연동 아키텍처 설계

현재 프로젝트 구조를 분석한 결과, **Upbit API + WebSocket + Redis** 연동을 위한 구현 방안을 제안합니다.

## 🏗️ 전체 아키텍처 설계

```
┌─────────────────┐    WebSocket    ┌──────────────────┐    Redis Pub/Sub    ┌─────────────────┐
│  웹 브라우저     │ ←──────────────→ │   Spring Boot    │ ←──────────────────→ │  Redis Docker   │
│  (Frontend)     │                 │   (Backend)      │                      │   Container     │
└─────────────────┘                 └──────────────────┘                      └─────────────────┘
                                             │                                          ▲
                                             │ HTTP REST                               │
                                             ▼                                          │
                                    ┌──────────────────┐    가격 데이터 캐싱             │
                                    │   Upbit API      │ ──────────────────────────────┘
                                    │  (WebSocket +    │
                                    │   REST API)      │
                                    └──────────────────┘
```

## 📋 필요한 추가 의존성

**build.gradle에 추가할 의존성:**
```gradle
// Redis
implementation 'org.springframework.boot:spring-boot-starter-data-redis'

// WebSocket Client (Upbit 연결용)
implementation 'org.java-websocket:Java-WebSocket'

// JSON 처리 강화
implementation 'org.json:json'
```

## 🔧 구현 구조

### 1. **Upbit WebSocket 클라이언트 모듈**
```java
@Component
public class UpbitWebSocketClient {
    // Upbit WebSocket API 연결
    // 실시간 가격 데이터 수신
    // Redis에 데이터 발행
}
```

### 2. **Redis 설정 및 Pub/Sub**
```java
@Configuration
public class RedisConfig {
    // Redis 연결 설정
    // Pub/Sub 리스너 설정
}

@Service  
public class RedisPriceService {
    // 가격 데이터 캐싱
    // Pub/Sub 메시지 발행/구독
}
```

### 3. **Spring Boot WebSocket 서버**
```java
@Configuration
@EnableWebSocket
public class WebSocketConfig {
    // 클라이언트용 WebSocket 엔드포인트
}

@Component
public class PriceWebSocketHandler {
    // 클라이언트와 실시간 통신
    // Redis에서 받은 데이터를 클라이언트로 전송
}
```

### 4. **데이터 플로우**
1. **Upbit → Redis**: Upbit WebSocket에서 실시간 가격 수신 → Redis에 저장 + Pub/Sub 발행
2. **Redis → Spring Boot**: Redis Pub/Sub 리스너가 데이터 수신
3. **Spring Boot → Client**: WebSocket을 통해 클라이언트에 실시간 전송

## 🐳 Docker 연동 현황
- **Redis 컨테이너**: 이미 `docker-compose.yml`에 구성됨 (포트 6379)
- **Spring Boot**: Redis 컨테이너와 연결 가능

## 📁 예상 파일 구조

```
backend/src/main/java/com/crypto/chatbot/
├── config/
│   ├── RedisConfig.java
│   └── WebSocketConfig.java
├── service/
│   ├── UpbitWebSocketClient.java
│   └── RedisPriceService.java
├── handler/
│   └── PriceWebSocketHandler.java
└── dto/
    ├── UpbitTickerData.java
    └── PriceMessage.java
```

## 🎯 구현 단계

1. **의존성 추가**: build.gradle에 Redis, WebSocket 클라이언트 의존성 추가
2. **Redis 설정**: Redis 연결 및 Pub/Sub 설정
3. **Upbit WebSocket 클라이언트**: 실시간 가격 데이터 수신 모듈
4. **Spring WebSocket 서버**: 프론트엔드와 실시간 통신
5. **데이터 플로우 연결**: Upbit → Redis → Spring Boot → Client

## 🚨 주요 고려사항

- **연결 안정성**: WebSocket 연결 끊김 시 자동 재연결
- **데이터 무결성**: Redis를 통한 데이터 캐싱 및 백업
- **성능 최적화**: 불필요한 데이터 전송 최소화
- **에러 핸들링**: 각 단계별 예외 처리

---

이 구조로 구현하면 실시간 암호화폐 가격을 효율적으로 관리하고 여러 클라이언트에게 동시 전송할 수 있습니다.