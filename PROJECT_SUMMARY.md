# MemeFusion Project Summary 📋

## 프로젝트 개요

**MemeFusion**은 사용자가 업로드한 얼굴 사진을 유명 밈 템플릿의 얼굴과 실제로 교체(face-swap)하여 개인화된 밈을 생성하는 AI 기반 웹 애플리케이션입니다.

### 핵심 특징

✅ **실제 얼굴 교체**: InsightFace + inswapper_128.onnx를 사용한 정확한 얼굴 교체  
✅ **Multi-Agent 시스템**: LangChain 기반 4개 전문화 에이전트 협업  
✅ **자동 템플릿 선택**: 사용자 힌트 기반 지능형 템플릿 매칭  
✅ **사용자 친화적 UI**: Streamlit을 통한 직관적인 웹 인터페이스  
✅ **안전 정책**: 부적절한 콘텐츠 필터링 및 윤리적 사용 가이드라인  

## 프로젝트 구조

```
memefusion/
├── app/
│   └── app.py                      # Streamlit 프론트엔드
├── backend/
│   ├── main.py                     # FastAPI 메인 애플리케이션
│   └── routers/
│       ├── templates.py            # 템플릿 API
│       └── swap.py                 # 얼굴 교체 API
├── agents/
│   ├── selector.py                 # MemeSelector Agent
│   ├── locator.py                  # FaceLocator Agent
│   ├── faceswap.py                 # FaceSwap Agent
│   ├── finalizer.py                # Finalizer Agent
│   └── pipeline.py                 # 파이프라인 오케스트레이션
├── tools/
│   ├── insight_loader.py           # InsightFace 모델 로더
│   └── image_ops.py                # 이미지 처리 유틸리티
├── data/
│   └── templates/                  # 밈 템플릿 이미지 저장소
├── docs/
│   ├── agent_definition.md         # 에이전트 상세 정의
│   ├── architecture.mmd            # 아키텍처 다이어그램
│   └── PRESENTATION_GUIDE.md       # 발표 가이드
├── tests/
│   └── test_swap.py                # 테스트 스위트
├── scripts/
│   └── create_test_template.py     # 테스트 템플릿 생성
├── outputs/                        # 생성된 결과 이미지
├── requirements.txt                # Python 의존성
├── setup.sh                        # 설치 스크립트
├── run_backend.sh                  # 백엔드 실행 스크립트
├── run_frontend.sh                 # 프론트엔드 실행 스크립트
├── README.md                       # 프로젝트 README
├── QUICKSTART.md                   # 빠른 시작 가이드
└── .env.example                    # 환경 변수 예시
```

## 기술 스택

| 레이어 | 기술 | 용도 |
|--------|------|------|
| **Frontend** | Streamlit | 사용자 인터페이스 |
| **Backend** | FastAPI | REST API 서버 |
| **Agents** | LangChain | 에이전트 오케스트레이션 |
| **Face Detection** | InsightFace (buffalo_l) | 얼굴 검출 및 분석 |
| **Face Swap** | inswapper_128.onnx | GAN 기반 얼굴 교체 |
| **Image Processing** | Pillow, OpenCV | 이미지 조작 |
| **Data Validation** | Pydantic | 데이터 검증 |
| **Testing** | pytest | 단위 테스트 |

## 4개 에이전트 상세

### 1. MemeSelector Agent
- **입력**: `user_hint` (예: "funny", "serious")
- **출력**: `template_id` (예: "distracted_boyfriend")
- **역할**: 사용자 힌트를 기반으로 적절한 밈 템플릿 선택
- **구현**: 규칙 기반 매핑 + 키워드 매칭

### 2. FaceLocator Agent
- **입력**: `template_path` (템플릿 이미지 경로)
- **출력**: `target_face` (얼굴 객체 + bbox + landmarks)
- **역할**: 템플릿에서 교체할 대상 얼굴 검출
- **구현**: InsightFace FaceAnalysis

### 3. FaceSwap Agent ⭐ 핵심
- **입력**: `user_path`, `template_path`
- **출력**: `swapped_image` (얼굴이 교체된 이미지)
- **역할**: 실제 얼굴 교체 수행
- **구현**: inswapper_128.onnx 모델 사용
- **기술**: RetinaFace + ArcFace + GAN-based swapping

### 4. Finalizer Agent
- **입력**: `swapped_image`, `caption`
- **출력**: `final_image` (자막, 워터마크 추가)
- **역할**: 최종 마무리 및 안전 정책 적용
- **구현**: PIL ImageDraw, 부적절한 콘텐츠 필터링

## 데이터 흐름

```
1. 사용자 → 얼굴 사진 업로드 + 힌트 입력
                ↓
2. MemeSelector → 템플릿 ID 선택
                ↓
3. FaceLocator → 템플릿 얼굴 검출 (내부)
                ↓
4. FaceSwap → 사용자 얼굴 ↔ 템플릿 얼굴 교체
                ↓
5. Finalizer → 자막 + 워터마크 추가
                ↓
6. 사용자 ← 완성된 밈 다운로드
```

## API 엔드포인트

### GET `/templates`
사용 가능한 밈 템플릿 목록 반환

**응답**:
```json
[
  {
    "id": "distracted_boyfriend",
    "name": "Distracted Boyfriend",
    "description": "주의가 산만한 남자친구",
    "path": "data/templates/distracted_boyfriend.jpg",
    "exists": true
  }
]
```

### POST `/swap`
얼굴 교체 수행

**요청**:
- `user_image`: 파일
- `user_hint`: 힌트 (예: "funny")
- `caption`: 자막 (선택)
- `template_id`: 템플릿 ID ("auto" 또는 특정 ID)

**응답**:
```json
{
  "success": true,
  "result_path": "/absolute/path/to/result.png",
  "template_id": "distracted_boyfriend",
  "message": "Face swap completed successfully!"
}
```

## 성능 지표

| 항목 | 값 |
|------|-----|
| 평균 처리 시간 (CPU) | 3-10초 |
| 평균 처리 시간 (GPU) | 1-3초 |
| 얼굴 검출 정확도 | 95%+ (정면 얼굴) |
| 지원 이미지 형식 | JPG, PNG, WEBP |
| 최적 입력 해상도 | 800x600 이상 |
| 출력 형식 | PNG (무손실) |

## 안전 및 윤리 정책

### 콘텐츠 필터링
- 부적절한 키워드 자막 차단
- 욕설, 혐오, 차별 표현 감지

### 투명성
- 모든 이미지에 "MemeFusion" 워터마크 표시
- AI 생성임을 명확히 표시

### 초상권 보호
- 사용자 동의 없는 타인 얼굴 사용 금지 안내
- 유명인 얼굴 오용 방지 가이드라인

### 데이터 보호
- 업로드된 이미지는 처리 후 삭제 옵션
- 개인정보 비수집 원칙

## 설치 및 실행

### 빠른 시작 (5분)

```bash
# 1. 설치
chmod +x setup.sh
./setup.sh

# 2. 템플릿 추가
# data/templates/ 폴더에 밈 이미지 복사

# 3. 백엔드 실행
./run_backend.sh

# 4. 프론트엔드 실행 (새 터미널)
./run_frontend.sh

# 5. 브라우저 열기
# http://localhost:8501
```

상세한 내용은 [QUICKSTART.md](QUICKSTART.md) 참조

## 테스트

```bash
# 전체 테스트 실행
pytest tests/ -v

# 특정 테스트
pytest tests/test_swap.py::TestFaceSwap::test_selector_basic -v

# 커버리지 포함
pytest tests/ --cov=agents --cov=tools --cov-report=html
```

## 확장 가능성

### MCP (Model Context Protocol) 통합
별도의 Meme Recommender 서비스를 MCP 서버로 구현하여 Selector Agent가 HTTP/gRPC로 질의

```
MemeSelector Agent → HTTP → Meme Recommender MCP Server
                              ↓
                    사용자 이력/트렌드 분석 기반 추천
                              ↓
                    추천 템플릿 목록 반환
```

### A2A (Agent-to-Agent) 통신
에이전트 간 직접 메시지 교환으로 품질 검증

```
FaceSwap Agent → message → QualityChecker Agent
                            ↓
                  얼굴 유사도 + 자연스러움 검증
                            ↓
                      OK / Retry 응답
```

### 추가 기능 아이디어
- 배치 처리 (여러 이미지 동시 처리)
- 동영상 지원 (프레임별 얼굴 교체)
- 감정 인식 (얼굴 표정에 맞는 템플릿 추천)
- 소셜 미디어 연동 (직접 공유)

## 제약사항 및 한계

### 기술적 제약
- 측면/가려진 얼굴: 정확도 저하
- 저해상도 이미지: 품질 저하
- 여러 얼굴 존재 시: 가장 큰 얼굴만 선택
- CPU 환경에서는 처리 시간이 김

### 윤리적 제약
- 타인의 동의 없는 얼굴 사용 금지
- 유명인 초상권 침해 주의
- 딥페이크 악용 가능성

### 개선 방향
- 모델 경량화 (ONNX → TensorRT)
- 멀티 GPU 지원
- 실시간 처리 최적화
- 더 정교한 안전 정책

## 학습 성과

### 기술적 학습
- ✅ Multi-Agent 시스템 설계 및 구현
- ✅ LangChain을 사용한 에이전트 오케스트레이션
- ✅ InsightFace 얼굴 인식 기술 활용
- ✅ FastAPI + Streamlit 통합 아키텍처
- ✅ 딥러닝 모델 배포 및 최적화

### 소프트웨어 공학
- ✅ 모듈화된 코드 구조
- ✅ RESTful API 설계
- ✅ 단위 테스트 작성
- ✅ 문서화 (README, API Docs, 주석)
- ✅ 버전 관리 (Git)

### 윤리 및 책임
- ✅ AI 윤리 고려 사항
- ✅ 초상권 및 개인정보 보호
- ✅ 투명성 및 설명 가능성
- ✅ 안전한 AI 배포

## 파일별 기능 요약

| 파일 | 라인 수 | 주요 기능 |
|------|---------|----------|
| `agents/selector.py` | ~150 | 템플릿 선택 로직 |
| `agents/locator.py` | ~100 | 얼굴 검출 |
| `agents/faceswap.py` | ~200 | 얼굴 교체 (핵심) |
| `agents/finalizer.py` | ~200 | 마무리 처리 |
| `agents/pipeline.py` | ~250 | 파이프라인 오케스트레이션 |
| `tools/insight_loader.py` | ~80 | InsightFace 초기화 |
| `tools/image_ops.py` | ~150 | 이미지 처리 유틸 |
| `backend/main.py` | ~100 | FastAPI 메인 |
| `backend/routers/swap.py` | ~150 | 얼굴 교체 API |
| `app/app.py` | ~300 | Streamlit UI |
| `tests/test_swap.py` | ~250 | 테스트 스위트 |
| **총계** | **~1900+** | |

## 종속성 (requirements.txt)

```
fastapi            # 백엔드 API 프레임워크
uvicorn            # ASGI 서버
streamlit          # 프론트엔드 프레임워크
langchain          # 에이전트 오케스트레이션
langchain-openai   # LangChain OpenAI 통합 (옵션)
pydantic           # 데이터 검증
python-dotenv      # 환경 변수 관리
pillow             # 이미지 처리
opencv-python      # 컴퓨터 비전
numpy              # 수치 계산
insightface        # 얼굴 인식 (핵심)
onnxruntime        # ONNX 모델 실행
requests           # HTTP 클라이언트
pytest             # 테스트 프레임워크
```

## 라이선스 및 출처

### 프로젝트 라이선스
Educational use only - 교육 목적 프로젝트

### 사용 라이브러리
- **InsightFace**: Apache 2.0 License
- **FastAPI**: MIT License
- **Streamlit**: Apache 2.0 License
- **LangChain**: MIT License

### 밈 이미지 저작권
⚠️ 밈 템플릿 이미지는 각각의 저작권자가 있을 수 있습니다. 교육 목적 또는 페어유즈(fair use) 범위 내에서만 사용하세요.

## 기여자

이 프로젝트는 SNU 핀테크 11기 AI 응용사례 과제의 일환으로 개발되었습니다.

## 참고 자료

- [InsightFace GitHub](https://github.com/deepinsight/insightface)
- [inswapper Documentation](https://github.com/deepinsight/insightface/tree/master/examples/in_swapper)
- [LangChain Documentation](https://python.langchain.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://streamlit.io/)

## 문의 및 지원

- 이슈: GitHub Issues 사용
- 문서: `docs/` 폴더 참조
- 빠른 시작: `QUICKSTART.md`
- 발표 자료: `docs/PRESENTATION_GUIDE.md`

---

**MemeFusion** - Transform your face into legendary memes! 🎭✨

