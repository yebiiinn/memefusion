# MemeFusion Agent Definition

## 개요

MemeFusion은 4개의 전문화된 에이전트가 협력하여 사용자 얼굴을 밈 템플릿과 교체하는 시스템입니다. 각 에이전트는 명확한 입력/출력과 책임을 가지며, LangChain 기반으로 오케스트레이션됩니다.

---

## 에이전트 상세 정의

### 1. MemeSelector Agent

**역할**: 사용자의 힌트를 기반으로 적절한 밈 템플릿을 선택합니다.

**입력**:
- `user_hint` (string): 사용자가 원하는 밈의 분위기나 키워드
  - 예: "funny", "serious", "ending", "재미", "진지", "종료" 등

**출력**:
- `template_id` (string): 선택된 템플릿의 고유 ID
  - 예: "distracted_boyfriend", "today_is_over", "is_this_a_pigeon"

**도구**:
- 규칙 기반 매핑 (keyword → template)
- (선택) LLM을 사용한 의미 기반 선택

**처리 로직**:
1. 사용자 힌트를 소문자로 변환
2. 직접 매칭 시도 (영어 키워드)
3. 부분 매칭 시도 (한글/영어 키워드)
4. 매칭 실패 시 기본 템플릿 반환 ("today_is_over")

**예시**:
```python
Input: "funny"
Output: "distracted_boyfriend"

Input: "오늘은 여기까지"
Output: "today_is_over"

Input: "이게 뭐지?"
Output: "is_this_a_pigeon"
```

---

### 2. FaceLocator Agent

**역할**: 템플릿 이미지에서 교체할 대상 얼굴을 검출하고 위치를 파악합니다.

**입력**:
- `template_path` (string): 템플릿 이미지 파일 경로

**출력**:
- `template_image` (numpy.ndarray): 템플릿 이미지 배열
- `target_face` (Face object): 검출된 얼굴 객체 (bbox, landmarks, embedding 포함)

**도구**:
- InsightFace FaceAnalysis (buffalo_l 모델)
- 얼굴 검출 및 분석

**처리 로직**:
1. 템플릿 이미지 로드
2. InsightFace로 모든 얼굴 검출
3. 얼굴 크기순으로 정렬 (가장 큰 얼굴이 주체)
4. 메인 얼굴 반환

**예외 처리**:
- 얼굴이 검출되지 않으면 `ValueError` 발생
- 얼굴 신뢰도가 낮으면 경고

**예시**:
```python
Input: "data/templates/distracted_boyfriend.jpg"
Output: (img_array, face_obj)
  - face_obj.bbox: [120, 45, 280, 210]
  - face_obj.det_score: 0.98
```

---

### 3. FaceSwap Agent

**역할**: InsightFace의 inswapper 모델을 사용하여 실제 얼굴 교체를 수행합니다.

**입력**:
- `user_path` (string): 사용자 얼굴 이미지 경로
- `template_path` (string): 템플릿 이미지 경로

**출력**:
- `swapped_image` (PIL.Image): 얼굴이 교체된 이미지

**도구**:
- InsightFace FaceAnalysis
- inswapper_128.onnx 모델
- 얼굴 임베딩 및 교체

**처리 로직**:
1. 템플릿 이미지 로드 및 대상 얼굴 검출 (Locator 로직 재사용)
2. 사용자 이미지 로드 및 얼굴 검출
3. 사용자 얼굴 중 신뢰도가 가장 높은 얼굴 선택
4. inswapper.get()으로 얼굴 교체 수행
5. 결과를 PIL Image로 변환하여 반환

**예외 처리**:
- 사용자 이미지에서 얼굴을 찾을 수 없으면 `ValueError`
- 템플릿에서 얼굴을 찾을 수 없으면 `ValueError`
- 교체 실패 시 상세 오류 메시지

**예시**:
```python
Input: 
  - user_path: "outputs/abc123_src.jpg"
  - template_path: "data/templates/distracted_boyfriend.jpg"
Output: PIL.Image (얼굴이 교체된 이미지)
```

**기술 세부사항**:
- 얼굴 검출: RetinaFace + 5-point landmarks
- 얼굴 임베딩: ArcFace (512-dim)
- 교체 방식: GAN-based face swapping (inswapper_128)
- paste_back=True: 자연스럽게 원본 이미지에 합성

---

### 4. Finalizer Agent

**역할**: 교체된 이미지에 자막, 워터마크를 추가하여 최종 결과물을 완성합니다.

**입력**:
- `swapped_image` (PIL.Image): 얼굴이 교체된 이미지
- `caption` (string): 추가할 자막 (선택)
- `add_watermark` (bool): 워터마크 추가 여부
- `max_size` (int): 최대 이미지 크기

**출력**:
- `final_image` (PIL.Image): 최종 완성된 이미지

**도구**:
- PIL ImageDraw, ImageFont
- 이미지 리사이징, 오버레이 합성

**처리 로직**:
1. 이미지 크기 조정 (max_size 이하로, 비율 유지)
2. 자막이 있으면 부적절한 내용 필터링 후 추가
   - 하단 14% 영역에 반투명 검은색 배경
   - 흰색 텍스트로 자막 렌더링
3. 워터마크 추가 (좌상단에 "MemeFusion")
4. 최종 이미지 반환

**안전 정책**:
- 부적절한 키워드가 포함된 자막은 거부
- 욕설, 혐오, 차별 표현 필터링

**예시**:
```python
Input:
  - swapped_image: PIL.Image
  - caption: "이게 뭐야?"
  - add_watermark: True
  - max_size: 1024
Output: PIL.Image (자막 + 워터마크가 추가된 최종 이미지)
```

---

## 파이프라인 오케스트레이션

### 전체 흐름

```
사용자 입력 (얼굴 사진 + 힌트)
    ↓
[1] MemeSelector Agent
    ├─ 입력: user_hint
    └─ 출력: template_id
    ↓
[2] FaceLocator Agent (내부)
    ├─ 입력: template_path
    └─ 출력: template_face
    ↓
[3] FaceSwap Agent
    ├─ 입력: user_path, template_path
    └─ 출력: swapped_image
    ↓
[4] Finalizer Agent
    ├─ 입력: swapped_image, caption
    └─ 출력: final_image
    ↓
결과 반환 (완성된 밈)
```

### LangChain 통합

```python
from langchain.chains import SequentialChain

# 각 에이전트를 LangChain Tool로 래핑
selector_tool = Tool(name="MemeSelector", func=select_template, ...)
swap_tool = Tool(name="FaceSwap", func=swap_user_to_template, ...)
finalizer_tool = Tool(name="Finalizer", func=finalize, ...)

# 순차 실행
chain = SequentialChain(
    chains=[selector_tool, swap_tool, finalizer_tool],
    input_variables=["user_path", "user_hint", "caption"],
    output_variables=["final_image", "template_id"]
)
```

---

## 확장 기능 (옵션)

### MCP (Model Context Protocol) 통합

**Meme Recommender Service** (별도 프로세스):
- 사용자 이력, 트렌드 분석 기반 템플릿 추천
- MemeSelector Agent가 HTTP/gRPC로 질의

```
MemeSelector Agent
    ↓ (HTTP Request)
Meme Recommender MCP Server
    ↓ (Response: recommended templates)
MemeSelector Agent
    ↓ (Final Selection)
```

### A2A (Agent-to-Agent) 통신

에이전트 간 직접 메시지 교환:
```
FaceSwap Agent ──message──> QualityChecker Agent
                            ↓
                   품질 검증 (얼굴 유사도, 자연스러움)
                            ↓
                   OK/Retry 응답
```

---

## 안전 및 윤리 정책

### 1. 초상권 보호
- 유명인 얼굴 오용 금지 안내
- 사용자 동의 없는 타인 얼굴 사용 금지

### 2. 콘텐츠 필터링
- 부적절한 자막 차단
- 혐오, 차별, 폭력 표현 감지

### 3. 데이터 보호
- 업로드된 사용자 이미지는 처리 후 삭제 옵션 제공
- 개인정보 비수집 원칙

### 4. 투명성
- 모든 이미지에 "AI 생성" 워터마크 표시
- 딥페이크 악용 방지

---

## 성능 및 제약사항

### 성능
- 평균 처리 시간: 3-10초 (CPU 기준)
- GPU 사용 시 1-3초로 단축 가능
- 모델 초기 로드: 최대 30초

### 제약사항
- 얼굴이 명확히 보이는 정면 사진 권장
- 측면, 가려진 얼굴은 정확도 저하
- 저해상도 이미지는 품질 저하
- 여러 얼굴이 있을 경우 가장 큰/신뢰도 높은 얼굴 선택

### 지원 이미지 포맷
- 입력: JPG, JPEG, PNG, WEBP
- 출력: PNG (무손실 압축)

---

## 테스트 시나리오

### 1. 정상 케이스
- 명확한 정면 얼굴 + 유효한 템플릿 → 성공

### 2. 얼굴 미검출
- 얼굴이 없는 이미지 → ValueError + 안내 메시지

### 3. 여러 얼굴
- 여러 사람이 있는 사진 → 가장 큰 얼굴 자동 선택

### 4. 부적절한 자막
- 욕설 포함 자막 → 자막 무시 처리

### 5. 존재하지 않는 템플릿
- 잘못된 template_id → 기본 템플릿 사용

---

## API 명세

### POST /swap
**Request**:
```
multipart/form-data:
  - user_image: file
  - user_hint: string
  - caption: string
  - template_id: string ("auto" or specific ID)
```

**Response**:
```json
{
  "success": true,
  "result_path": "/path/to/result.png",
  "template_id": "distracted_boyfriend",
  "message": "Face swap completed successfully!"
}
```

### GET /templates
**Response**:
```json
[
  {
    "id": "distracted_boyfriend",
    "name": "Distracted Boyfriend",
    "description": "주의가 산만한 남자친구",
    "path": "data/templates/distracted_boyfriend.jpg",
    "exists": true
  },
  ...
]
```

---

## 참고 자료

- InsightFace: https://github.com/deepinsight/insightface
- inswapper: https://github.com/deepinsight/insightface/tree/master/examples/in_swapper
- LangChain: https://python.langchain.com/
- FastAPI: https://fastapi.tiangolo.com/
- Streamlit: https://streamlit.io/

