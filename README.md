# MemeFusion Agent - Face Swap Guaranteed 🎭

사용자가 업로드한 얼굴 사진을 유명 밈 템플릿의 얼굴과 실제로 교체(face-swap)하여 결과 짤을 생성하는 웹앱.

## 🎯 주요 기능

- **실제 Face-Swap**: insightface + inswapper_128.onnx를 사용한 정확한 얼굴 교체
- **4개 에이전트 파이프라인**: LangChain 기반 Selector → Locator → Swap → Finalizer
- **자동 밈 선택**: 사용자 힌트에 따라 적절한 밈 템플릿 자동 선택
- **자막 및 워터마크**: 결과물에 커스텀 자막 추가 가능

## 🧱 기술 스택

- **Frontend**: Streamlit
- **Backend**: FastAPI
- **Agents**: LangChain
- **Face-swap**: insightface + onnxruntime (inswapper_128.onnx)
- **Vision**: OpenCV, Pillow, numpy

## 📦 설치

```bash
# 가상환경 생성 및 활성화
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 패키지 설치
pip install -r requirements.txt

# 환경 변수 설정
cp .env.example .env
# .env 파일을 열어 필요한 값 입력
```

**참고**: 최초 실행 시 `inswapper_128.onnx` 모델이 자동으로 다운로드됩니다 (~500MB).

## 🚀 실행

### 1. Backend API 서버 시작

```bash
uvicorn backend.main:app --reload --port 8000
```

### 2. Streamlit 프론트엔드 시작 (새 터미널)

```bash
streamlit run app/app.py
```

브라우저에서 `http://localhost:8501` 접속

## 📁 프로젝트 구조

```
memefusion/
├── app/
│   └── app.py              # Streamlit 프론트엔드
├── backend/
│   ├── main.py             # FastAPI 메인
│   └── routers/
│       ├── templates.py    # 템플릿 조회 API
│       └── swap.py         # Face-swap API
├── agents/
│   ├── selector.py         # MemeSelector Agent
│   ├── locator.py          # FaceLocator Agent
│   ├── faceswap.py         # FaceSwap Agent
│   ├── finalizer.py        # Finalizer Agent
│   └── pipeline.py         # 에이전트 오케스트레이션
├── tools/
│   ├── insight_loader.py   # insightface 초기화
│   └── image_ops.py        # 이미지 처리 유틸
├── data/
│   └── templates/          # 밈 템플릿 이미지
├── docs/
│   ├── agent_definition.md # 에이전트 상세 정의
│   └── architecture.mmd    # 아키텍처 다이어그램
├── tests/
│   └── test_swap.py        # 테스트
├── outputs/                # 생성된 결과물
├── requirements.txt
├── .env.example
└── README.md
```

## 🤖 에이전트 아키텍처

### 1. MemeSelector Agent
- **입력**: user_hint (예: "funny", "serious", "ending")
- **출력**: template_id
- **역할**: 사용자 힌트를 기반으로 적절한 밈 템플릿 선택

### 2. FaceLocator Agent
- **입력**: template_image
- **출력**: target_face_bbox, landmarks
- **역할**: 템플릿에서 교체할 대상 얼굴 검출 및 위치 파악

### 3. FaceSwap Agent
- **입력**: user_face, template_face
- **출력**: swapped_image
- **역할**: insightface를 사용한 실제 얼굴 교체 수행

### 4. Finalizer Agent
- **입력**: swapped_image, caption
- **출력**: final_image
- **역할**: 자막, 워터마크 추가 등 최종 마무리

## 🧪 테스트

```bash
pytest tests/test_swap.py -v
```

## 📊 API 엔드포인트

### GET `/templates`
사용 가능한 밈 템플릿 목록 조회

### POST `/swap`
얼굴 교체 수행
- **파라미터**:
  - `user_image`: 업로드할 사용자 얼굴 이미지
  - `user_hint`: 밈 분위기 (예: "funny", "serious")
  - `caption`: 추가할 자막 (선택)
  - `template_id`: 특정 템플릿 ID (선택, "auto"면 자동 선택)

## ⚠️ 주의사항

- 얼굴이 명확하게 나온 정면 사진을 사용하세요
- 템플릿 이미지에도 명확한 얼굴이 있어야 합니다
- 초상권 및 윤리적 사용에 유의하세요

## 🔒 안전 정책

- 부적절한 콘텐츠 생성 방지
- 초상권 침해 방지를 위한 가이드라인 준수
- 유명인 얼굴 오용 금지

## 📝 라이선스

Educational use only - 교육용 프로젝트

