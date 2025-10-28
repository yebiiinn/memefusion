# MemeFusion Documentation Index 📚

프로젝트의 모든 문서와 파일을 쉽게 찾을 수 있도록 정리한 인덱스입니다.

## 🚀 시작하기

| 문서 | 설명 | 대상 |
|------|------|------|
| [README.md](README.md) | 프로젝트 전체 개요 및 기능 소개 | 모든 사용자 |
| [QUICKSTART.md](QUICKSTART.md) | 5분 안에 시작하는 빠른 가이드 | 초보자 |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | 프로젝트 요약 및 주요 내용 | 리뷰어, 발표자 |

**빠른 시작**:
```bash
./setup.sh              # 설치
./run_backend.sh        # 백엔드 실행
./run_frontend.sh       # 프론트엔드 실행
```

---

## 📖 사용자 가이드

### 설치 및 설정

| 파일 | 용도 |
|------|------|
| [setup.sh](setup.sh) | 자동 설치 스크립트 |
| [requirements.txt](requirements.txt) | Python 패키지 의존성 |
| [.env.example](.env.example) | 환경 변수 예시 |
| [verify_setup.py](verify_setup.py) | 설치 검증 스크립트 |

### 실행 스크립트

| 파일 | 실행 대상 |
|------|----------|
| [run_backend.sh](run_backend.sh) | FastAPI 백엔드 서버 |
| [run_frontend.sh](run_frontend.sh) | Streamlit 프론트엔드 |

### 문제 해결

| 문서 | 내용 |
|------|------|
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | 일반적인 문제와 해결 방법 |

---

## 🏗 아키텍처 및 기술 문서

### 전체 구조

| 문서 | 설명 |
|------|------|
| [docs/architecture.mmd](docs/architecture.mmd) | 시스템 아키텍처 다이어그램 (Mermaid) |
| [docs/agent_definition.md](docs/agent_definition.md) | 4개 에이전트 상세 정의 |

### 에이전트별 문서

| 에이전트 | 파일 | 역할 |
|----------|------|------|
| **MemeSelector** | [agents/selector.py](agents/selector.py) | 템플릿 선택 |
| **FaceLocator** | [agents/locator.py](agents/locator.py) | 얼굴 검출 |
| **FaceSwap** | [agents/faceswap.py](agents/faceswap.py) | 얼굴 교체 (핵심) |
| **Finalizer** | [agents/finalizer.py](agents/finalizer.py) | 최종 마무리 |
| **Pipeline** | [agents/pipeline.py](agents/pipeline.py) | 오케스트레이션 |

---

## 💻 소스 코드

### 프론트엔드

| 파일 | 설명 |
|------|------|
| [app/app.py](app/app.py) | Streamlit 웹 인터페이스 (~300줄) |

### 백엔드 API

| 파일 | 설명 |
|------|------|
| [backend/main.py](backend/main.py) | FastAPI 메인 애플리케이션 |
| [backend/routers/templates.py](backend/routers/templates.py) | 템플릿 조회 API |
| [backend/routers/swap.py](backend/routers/swap.py) | 얼굴 교체 API |

### 도구 및 유틸리티

| 파일 | 기능 |
|------|------|
| [tools/insight_loader.py](tools/insight_loader.py) | InsightFace 모델 로더 |
| [tools/image_ops.py](tools/image_ops.py) | 이미지 처리 (자막, 워터마크) |

### 에이전트 (상세)

| 파일 | 입력 | 출력 | 핵심 기술 |
|------|------|------|----------|
| [agents/selector.py](agents/selector.py) | user_hint | template_id | 규칙 기반 매칭 |
| [agents/locator.py](agents/locator.py) | template_path | target_face | InsightFace FaceAnalysis |
| [agents/faceswap.py](agents/faceswap.py) | user_face, template | swapped_image | inswapper_128.onnx |
| [agents/finalizer.py](agents/finalizer.py) | swapped_image, caption | final_image | PIL ImageDraw |
| [agents/pipeline.py](agents/pipeline.py) | - | - | LangChain 오케스트레이션 |

---

## 🧪 테스트

| 파일 | 설명 |
|------|------|
| [tests/test_swap.py](tests/test_swap.py) | 단위 테스트 스위트 |

**실행 방법**:
```bash
pytest tests/ -v
pytest tests/test_swap.py::TestFaceSwap -v
```

---

## 📊 데이터 및 리소스

### 템플릿 이미지

| 디렉토리 | 내용 |
|----------|------|
| [data/templates/](data/templates/) | 밈 템플릿 이미지 저장소 |
| [data/templates/README.md](data/templates/README.md) | 템플릿 추가 가이드 |

### 출력 이미지

| 디렉토리 | 내용 |
|----------|------|
| [outputs/](outputs/) | 생성된 밈 이미지 저장 |

---

## 🎓 발표 및 교육 자료

| 문서 | 용도 |
|------|------|
| [docs/PRESENTATION_GUIDE.md](docs/PRESENTATION_GUIDE.md) | 발표 자료 가이드 (10-15분) |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | 프로젝트 요약 (리뷰용) |

**발표 준비 체크리스트**:
- [ ] 템플릿 이미지 3개 이상 준비
- [ ] 테스트 사진 준비 (본인 얼굴)
- [ ] 백엔드/프론트엔드 사전 테스트
- [ ] 결과 이미지 미리 생성 (백업)
- [ ] 발표 슬라이드 작성

---

## 🛠 스크립트 및 유틸리티

| 스크립트 | 기능 |
|----------|------|
| [setup.sh](setup.sh) | 자동 설치 및 설정 |
| [run_backend.sh](run_backend.sh) | 백엔드 실행 |
| [run_frontend.sh](run_frontend.sh) | 프론트엔드 실행 |
| [verify_setup.py](verify_setup.py) | 설치 검증 |
| [scripts/create_test_template.py](scripts/create_test_template.py) | 테스트 템플릿 생성 |

---

## 📝 설정 파일

| 파일 | 용도 |
|------|------|
| [requirements.txt](requirements.txt) | Python 패키지 목록 |
| [.env.example](.env.example) | 환경 변수 템플릿 |
| [.gitignore](.gitignore) | Git 제외 파일 |

---

## 🔍 파일 찾기 가이드

### "X를 하고 싶은데, 어떤 파일을 봐야 하나요?"

#### 설치하고 싶어요
→ [QUICKSTART.md](QUICKSTART.md) → [setup.sh](setup.sh)

#### 실행하고 싶어요
→ [run_backend.sh](run_backend.sh) + [run_frontend.sh](run_frontend.sh)

#### 문제가 생겼어요
→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

#### 템플릿을 추가하고 싶어요
→ [data/templates/README.md](data/templates/README.md)

#### 에이전트가 어떻게 작동하는지 알고 싶어요
→ [docs/agent_definition.md](docs/agent_definition.md)

#### 발표 자료를 만들고 싶어요
→ [docs/PRESENTATION_GUIDE.md](docs/PRESENTATION_GUIDE.md)

#### API를 직접 호출하고 싶어요
→ 백엔드 실행 후 http://localhost:8000/docs

#### 코드를 수정하고 싶어요
- 템플릿 선택 로직: [agents/selector.py](agents/selector.py)
- 얼굴 교체 로직: [agents/faceswap.py](agents/faceswap.py)
- UI 변경: [app/app.py](app/app.py)
- API 엔드포인트: [backend/routers/](backend/routers/)

#### 테스트하고 싶어요
→ [tests/test_swap.py](tests/test_swap.py)

---

## 📈 프로젝트 통계

| 항목 | 값 |
|------|-----|
| 총 Python 파일 | ~15개 |
| 총 코드 라인 수 | ~2000+ 줄 |
| 에이전트 수 | 4개 |
| API 엔드포인트 | 4개 |
| 테스트 케이스 | 15+ 개 |
| 문서 페이지 | 10+ 개 |

---

## 🔗 외부 참고 자료

### 기술 문서
- [InsightFace GitHub](https://github.com/deepinsight/insightface)
- [inswapper Documentation](https://github.com/deepinsight/insightface/tree/master/examples/in_swapper)
- [LangChain Docs](https://python.langchain.com/)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Streamlit Docs](https://streamlit.io/)

### 밈 리소스
- [Know Your Meme](https://knowyourmeme.com/)
- [Imgflip Meme Templates](https://imgflip.com/memetemplates)

---

## 📂 디렉토리 구조 (전체)

```
memefusion/
├── app/
│   └── app.py                      # Streamlit UI
├── backend/
│   ├── main.py                     # FastAPI main
│   └── routers/
│       ├── __init__.py
│       ├── templates.py            # 템플릿 API
│       └── swap.py                 # 얼굴 교체 API
├── agents/
│   ├── __init__.py
│   ├── selector.py                 # Agent 1
│   ├── locator.py                  # Agent 2
│   ├── faceswap.py                 # Agent 3
│   ├── finalizer.py                # Agent 4
│   └── pipeline.py                 # Orchestrator
├── tools/
│   ├── __init__.py
│   ├── insight_loader.py           # InsightFace loader
│   └── image_ops.py                # Image utilities
├── data/
│   └── templates/
│       ├── README.md               # 템플릿 가이드
│       └── .gitkeep
├── docs/
│   ├── agent_definition.md         # 에이전트 정의
│   ├── architecture.mmd            # 아키텍처 다이어그램
│   └── PRESENTATION_GUIDE.md       # 발표 가이드
├── tests/
│   ├── __init__.py
│   └── test_swap.py                # 테스트
├── scripts/
│   └── create_test_template.py     # 유틸리티
├── outputs/
│   └── .gitkeep
├── README.md                       # 메인 README
├── QUICKSTART.md                   # 빠른 시작
├── PROJECT_SUMMARY.md              # 프로젝트 요약
├── TROUBLESHOOTING.md              # 문제 해결
├── INDEX.md                        # 이 파일
├── requirements.txt                # 의존성
├── .env.example                    # 환경 변수
├── .gitignore
├── setup.sh                        # 설치 스크립트
├── run_backend.sh                  # 백엔드 실행
├── run_frontend.sh                 # 프론트엔드 실행
└── verify_setup.py                 # 검증 스크립트
```

---

## 🎯 학습 경로

### 초보자 경로
1. [README.md](README.md) - 개요 이해
2. [QUICKSTART.md](QUICKSTART.md) - 설치 및 실행
3. [app/app.py](app/app.py) - UI 코드 살펴보기
4. [agents/selector.py](agents/selector.py) - 간단한 에이전트 이해

### 중급 경로
1. [docs/agent_definition.md](docs/agent_definition.md) - 에이전트 상세 이해
2. [agents/pipeline.py](agents/pipeline.py) - 파이프라인 흐름
3. [agents/faceswap.py](agents/faceswap.py) - 핵심 로직
4. [backend/routers/swap.py](backend/routers/swap.py) - API 구현

### 고급 경로
1. [docs/architecture.mmd](docs/architecture.mmd) - 전체 아키텍처
2. [tools/insight_loader.py](tools/insight_loader.py) - 모델 로딩
3. [tests/test_swap.py](tests/test_swap.py) - 테스트 작성
4. 확장 기능 구현 (MCP/A2A)

---

## ✅ 체크리스트

### 설치 완료 체크리스트
- [ ] Python 3.8+ 설치
- [ ] 가상환경 생성
- [ ] requirements.txt 설치
- [ ] verify_setup.py 실행 성공
- [ ] 템플릿 이미지 1개 이상 추가

### 실행 확인 체크리스트
- [ ] 백엔드 실행 성공 (http://localhost:8000)
- [ ] API docs 접속 (http://localhost:8000/docs)
- [ ] 프론트엔드 실행 성공 (http://localhost:8501)
- [ ] 테스트 이미지 업로드 성공
- [ ] 얼굴 교체 결과 생성 성공

### 발표 준비 체크리스트
- [ ] [docs/PRESENTATION_GUIDE.md](docs/PRESENTATION_GUIDE.md) 읽기
- [ ] 발표 슬라이드 작성
- [ ] 시연 환경 테스트
- [ ] 백업 결과 이미지 준비
- [ ] 예상 질문 답변 준비

---

**Happy Coding! 🎭✨**

이 인덱스가 도움이 되었다면, 다음 단계로 [QUICKSTART.md](QUICKSTART.md)를 읽어보세요!

