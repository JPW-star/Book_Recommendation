# 🏗️ Backend System Architecture

이 문서는 **Book Community Project**의 백엔드 시스템 설계와 구현 로직을 상세히 기술한 아키텍처 문서입니다. 개발자가 시스템의 내부 구조를 이해하고 유지보수할 수 있도록 작성되었습니다.

---

## 1. 시스템 개요 (System Overview)

본 프로젝트는 **Django REST Framework (DRF)**를 기반으로 구축된 도서 커뮤니티 및 AI 추천 서비스입니다.
안정적인 데이터 관리(RDBMS)와 유연한 AI 서비스(OpenAI)를 결합한 **Hybrid Architecture**를 채택했습니다.

### 핵심 기술 스택
- **Framework**: Django 5.2, DRF
- **Language**: Python 3.x
- **Database**: SQLite (개발용) -> (배포 시 PostgreSQL 전환 용이)
- **External API**: OpenAI API (via SSAFY GMS Proxy)
- **Auth**: Token Authentication (dj-rest-auth)

---

## 2. 디렉토리 구조 및 앱 설계 (App Structure)

프로젝트는 기능 단위로 명확하게 분리된 4개의 메인 앱(Application)으로 구성됩니다.

```bash
BOOK_BACK/
├── book_system/      # [Core] 설정 (settings, urls, wsgi)
├── accounts/         # [User] 회원가입, 로그인, 팔로우, 프로필
├── books/            # [Domain] 도서 데이터 관리, 검색, 좋아요
├── threads/          # [Community] 게시글, 댓글 CRUD
├── recommendations/  # [AI] OpenAI 연동 및 추천 로직
└── manage.py
```

---

## 3. 핵심 도메인 로직 (Domain Logic)

### 3.1 🔐 Accounts App (인증 및 유저 관리)
- **Custom User Model**: Django 기본 User 모델을 확장하지 않고, `AbstractUser`를 상속받아 커스터마이징했습니다. (`nickname`, `followers` 등 추가 필드 확장성 확보)
- **Authentication Flow**:
  1. 클라이언트 로그인 요청 (`/dj-rest-auth/login/`)
  2. 서버 검증 후 **Token** 발급
  3. 이후 모든 요청 헤더에 `Authorization: Token <key>` 포함

### 3.2 📚 Books App (도서 데이터)
- **데이터 소스**: 알라딘 API 등을 통해 수집된 초기 데이터를 `fixtures/`로 관리하여 DB를 구축했습니다.
- **Many-to-Many**: `User`와 `Book` 사이의 **좋아요(Like)** 관계를 N:M으로 설정하여 양방향 조회가 가능합니다.
- **Optimization**: 검색 성능 향상을 위해 주요 필드(제목, 저자)에 대한 인덱싱 고려 구조입니다.

### 3.3 💬 Threads App (커뮤니티)
- **Nested Structure**: `Thread`(게시글) -> `Comment`(댓글)의 계층 구조를 가집니다.
- **Permissions**:
  - **IsAuthenticatedOrReadOnly**: 로그인한 유저는 쓰기/수정 가능, 비로그인 유저는 조회만 가능하도록 권한을 제어합니다.

---

## 4. 🧠 AI Recommendation Architecture (핵심 기능)

본 프로젝트의 기술적 차별점인 **"DB 기반 AI 맞춤 추천"** 시스템의 설계 프로세스입니다.

### 4.1 문제 정의 (Problem Statement)
일반적인 LLM(GPT)은 최신 데이터를 모르거나, 존재하지 않는 책을 추천하는 **할루시네이션(Hallucination)** 문제가 있습니다. 이를 해결하기 위해 **Context Injection** 기법을 도입했습니다.

### 4.2 처리 흐름 (Processing Pipeline)

#### [Step 1] 후보군 추출 (Candidate Selection)
- 사용자가 선택한 장르(`genre="소설"`)에 해당하는 책을 DB에서 **최대 100권** 추출합니다.
- **목적**: AI가 엉뚱한 책을 추천하지 못하도록 "정답 범위"를 제한합니다.

#### [Step 2] 프롬프트 엔지니어링 (Context Injection)
- 추출된 100권의 책 제목 리스트를 시스템 프롬프트에 주입합니다.
- **Prompt**: *"아래 [도서 목록]에 있는 책 중에서만 골라. 목록에 없으면 추천하지 마."*

#### [Step 3] AI 추론 및 파싱 (Reasoning)
- OpenAI 모델(`gpt-5-nano`)이 사용자 니즈(분위기, 난이도)를 분석하여 최적의 책 3권을 선정합니다.
- 응답은 반드시 `JSON` 형식으로 받아 파싱의 정확도를 높입니다.

#### [Step 4] 메모리 매칭 (In-Memory Matching)
- **Why?**: AI가 추천한 책 정보를 다시 DB에서 조회하면(SELECT) 비효율적입니다(N+1 문제).
- **How?**: [Step 1]에서 이미 메모리에 로드해둔 `candidate_books` 리스트에서 파이썬 로직으로 즉시 매칭합니다. (DB 접근 최소화)

#### [Step 5] Fallback (안전장치)
- 만약 AI가 추천한 책이 매칭되지 않거나 에러가 발생하면, 해당 장르의 **인기 도서(베스트셀러)** 3권을 자동으로 반환하여 서비스 중단을 막습니다.

---

## 5. 배포 및 환경 설정 (Deployment Strategy)

### 환경 분리 (Environment Separation)
`settings.py` 하나로 개발/배포 환경을 스위칭하는 로직이 적용되어 있습니다.
'.env' 파일의 `DJANGO_ENV` 환경 변수를 통해 개발/배포 환경을 구분합니다.

- **Development**:
  - `DEBUG = True`
  - `ALLOWED_HOSTS = ['*']`
  - `CORS_ALLOW_ALL_ORIGINS = True`
  
- **Production** (`DJANGO_ENV=production` 시):
  - `DEBUG = False`
  - `ALLOWED_HOSTS`: 지정된 도메인만 허용
  - `CORS`: 지정된 프론트엔드 오리진만 허용 (`settings.py` 내 로직 참조)

---

## 6. 향후 개선 사항 (Future Roadmap)
- [ ] **Vector Search 도입**: 현재의 텍스트 매칭 대신, pgvector 등을 활용한 임베딩(Vector) 유사도 검색으로 추천 성능 고도화.
- [ ] **Caching**: Redis를 도입하여 인기 있는 추천 요청 결과를 캐싱, API 비용 절감.
