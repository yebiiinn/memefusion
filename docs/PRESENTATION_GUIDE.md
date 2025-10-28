# MemeFusion 발표 자료 가이드 📊

발표 시 포함해야 할 핵심 내용과 시연 시나리오입니다.

## 🎯 발표 구조 (10-15분)

### 1. 프로젝트 소개 (2분)

**슬라이드 1: 타이틀**
```
🎭 MemeFusion
AI-Powered Face Swap for Personalized Memes

LangChain 기반 Multi-Agent System
```

**슬라이드 2: 문제 정의**
- 밈은 현대 커뮤니케이션의 핵심
- 기존 문제:
  - 단순 텍스트 편집만 가능
  - 얼굴 교체는 전문 도구 필요
  - 복잡한 프로세스
- **우리의 솔루션**: 원클릭 AI 얼굴 교체

**슬라이드 3: 핵심 기능**
- ✅ **실제 얼굴 교체** (단순 붙여넣기 X)
- ✅ InsightFace + inswapper_128.onnx
- ✅ 자동 템플릿 선택 (힌트 기반)
- ✅ 4개 전문화 에이전트 협업
- ✅ LangChain 오케스트레이션

---

### 2. 아키텍처 설명 (3분)

**슬라이드 4: 시스템 구조**

```
Frontend (Streamlit)
    ↓
Backend API (FastAPI)
    ↓
Agent Pipeline (LangChain)
    ├─ Selector Agent
    ├─ Locator Agent
    ├─ FaceSwap Agent
    └─ Finalizer Agent
    ↓
AI Models (InsightFace)
```

**슬라이드 5: 4개 에이전트 상세**

| 에이전트 | 역할 | 입력 | 출력 |
|---------|------|------|------|
| **Selector** | 템플릿 선택 | user_hint | template_id |
| **Locator** | 얼굴 검출 | template_path | target_face |
| **FaceSwap** | 얼굴 교체 | user_face, template | swapped_image |
| **Finalizer** | 마무리 | swapped_image, caption | final_image |

**슬라이드 6: 데이터 흐름**

```mermaid
graph LR
    A[User Photo + Hint] --> B[Selector Agent]
    B --> C[template_id]
    C --> D[Locator Agent]
    D --> E[FaceSwap Agent]
    E --> F[swapped_image]
    F --> G[Finalizer Agent]
    G --> H[Final Meme!]
```

**슬라이드 7: 기술 스택**

| 레이어 | 기술 |
|--------|------|
| Frontend | Streamlit |
| Backend | FastAPI |
| Agents | LangChain |
| Face Detection | InsightFace (buffalo_l) |
| Face Swap | inswapper_128.onnx |
| Image Processing | Pillow, OpenCV |

---

### 3. 에이전트 상세 (4분)

**슬라이드 8: Agent 1 - MemeSelector**

```python
# 입력: "funny"
# 처리: 규칙 기반 + LLM 보조
# 출력: "distracted_boyfriend"

BASIC_TEMPLATES = {
    "funny": "distracted_boyfriend",
    "ending": "today_is_over",
    "serious": "is_this_a_pigeon"
}
```

**핵심 코드 (보여줄 부분)**:
```python
def select_template(hint: str) -> str:
    hint_lower = hint.lower().strip()
    
    # 직접 매칭
    if hint_lower in BASIC_TEMPLATES:
        return BASIC_TEMPLATES[hint_lower]
    
    # 키워드 부분 매칭
    for keyword, template_id in KEYWORD_MAPPING.items():
        if keyword in hint_lower:
            return template_id
    
    return "today_is_over"  # 기본값
```

**슬라이드 9: Agent 2 - FaceLocator**

```python
# 입력: template_path
# 처리: InsightFace 얼굴 검출
# 출력: target_face (bbox, landmarks)

app = FaceAnalysis(name="buffalo_l")
faces = app.get(img_array)

# 가장 큰 얼굴 선택 (밈의 주체)
faces.sort(key=lambda f: face_area, reverse=True)
main_face = faces[0]
```

**슬라이드 10: Agent 3 - FaceSwap** ⭐ **핵심**

```python
# 입력: user_face, template_face
# 처리: inswapper 모델로 실제 교체
# 출력: swapped_image

swapper = get_model('inswapper_128.onnx')
result = swapper.get(
    tpl_img, 
    tpl_face, 
    usr_face, 
    paste_back=True  # 자연스럽게 합성
)
```

**기술 세부사항**:
- RetinaFace: 얼굴 검출
- ArcFace: 512-dim 임베딩
- GAN-based swapping: 자연스러운 교체

**슬라이드 11: Agent 4 - Finalizer**

```python
# 입력: swapped_image, caption
# 처리: 자막, 워터마크 추가
# 출력: final_image

# 1. 이미지 리사이징
img = resize_image(img, max_size=1024)

# 2. 자막 추가 (부적절한 내용 필터링)
if caption and is_appropriate(caption):
    img = add_caption(img, caption)

# 3. 워터마크
img = add_watermark(img, "MemeFusion")
```

---

### 4. 실시간 시연 (4분) ⭐ **중요**

**시연 시나리오**:

1. **준비 단계**
   - 백엔드 실행 확인
   - Streamlit 앱 열기
   - 테스트 사진 준비 (자신의 얼굴 사진)

2. **시연 1: Auto 모드**
   ```
   - 사진 업로드: [자신의 얼굴]
   - 힌트 선택: "funny"
   - 자막 입력: "When you understand AI agents"
   - [Create MemeFusion!] 클릭
   - 결과 표시 (3-10초 대기)
   - 다운로드
   ```

3. **시연 2: Manual 모드**
   ```
   - 다른 사진 업로드
   - Manual 모드 선택
   - 특정 템플릿 선택: "surprised_pikachu"
   - 자막: "Wow, this actually works!"
   - [Create MemeFusion!] 클릭
   - 결과 표시
   ```

4. **API 문서 보여주기**
   ```
   http://localhost:8000/docs
   - GET /templates: 템플릿 목록
   - POST /swap: 얼굴 교체 실행
   - Swagger UI에서 직접 테스트 가능
   ```

**시연 팁**:
- ✅ 미리 테스트해서 작동 확인
- ✅ 결과 이미지 몇 개 미리 준비 (실패 대비)
- ✅ 재미있는 자막으로 청중 참여
- ⚠️ 얼굴 검출 실패 케이스도 보여주기 (투명성)

---

### 5. 특별 기능 & 확장 (2분)

**슬라이드 12: 안전 및 윤리 정책**

```
✅ 부적절한 자막 필터링
✅ 워터마크로 AI 생성 표시
✅ 초상권 보호 가이드라인
✅ 딥페이크 악용 방지
```

**슬라이드 13: 확장 가능성 (옵션)**

**MCP (Model Context Protocol) 통합**:
```
MemeSelector Agent
    ↓ HTTP Request
Meme Recommender MCP Server
    - 사용자 이력 분석
    - 트렌드 기반 추천
    ↓ Response
MemeSelector Agent
```

**A2A (Agent-to-Agent) 통신**:
```
FaceSwap Agent → QualityChecker Agent
                 ↓
        품질 검증 (유사도, 자연스러움)
                 ↓
            OK / Retry 응답
```

**슬라이드 14: 성능 및 제약사항**

| 항목 | 값 |
|------|-----|
| 평균 처리 시간 | 3-10초 (CPU) |
| GPU 사용 시 | 1-3초 |
| 지원 형식 | JPG, PNG, WEBP |
| 최적 입력 | 정면 얼굴, 800x600+ |

**제약사항**:
- 측면/가려진 얼굴: 정확도 저하
- 여러 얼굴: 가장 큰 얼굴 자동 선택
- 저해상도: 품질 저하

---

### 6. 결론 (1분)

**슬라이드 15: 핵심 달성 사항**

✅ **실제 얼굴 교체 구현** (InsightFace + inswapper)
✅ **4개 전문화 에이전트** (명확한 역할 분리)
✅ **LangChain 파이프라인** (오케스트레이션)
✅ **사용자 친화적 UI** (Streamlit)
✅ **안전 정책** (윤리적 사용)

**슬라이드 16: 배운 점**

- Multi-Agent 시스템 설계
- InsightFace 얼굴 인식 기술
- LangChain을 사용한 에이전트 협업
- FastAPI + Streamlit 통합
- 딥러닝 모델 배포 및 최적화

**슬라이드 17: Q&A**

```
감사합니다! 🎭

질문 받겠습니다.

GitHub: [repository-link]
Demo: [live-demo-link]
```

---

## 🎬 시연 체크리스트

**사전 준비**:
- [ ] 백엔드 서버 실행 (미리 켜두기)
- [ ] Streamlit 앱 실행 및 테스트
- [ ] 템플릿 이미지 3개 이상 준비
- [ ] 테스트 사진 2-3개 준비 (본인 얼굴)
- [ ] 결과 이미지 미리 생성 (백업용)
- [ ] 인터넷 연결 확인 (모델 다운로드 필요 시)
- [ ] 화면 녹화 시작 (백업)

**시연 중**:
- [ ] 터미널 출력 보여주기 (로그)
- [ ] 각 에이전트 동작 설명
- [ ] 얼굴 검출 성공 메시지
- [ ] 최종 결과 확대해서 보여주기
- [ ] API 문서 (Swagger) 간단히 시연

**실패 대응**:
- [ ] 얼굴 검출 실패 → "명확한 얼굴이 필요합니다" 설명
- [ ] 서버 오류 → 미리 준비한 결과 이미지 보여주기
- [ ] 느린 처리 → "CPU에서는 시간이 걸립니다" 설명

---

## 📊 슬라이드 디자인 팁

**색상 테마**:
- 주 색상: #FF6B6B (붉은 주황)
- 보조 색상: #4ECDC4 (청록)
- 배경: #F7F7F7 (밝은 회색) 또는 #FFFFFF (흰색)

**폰트**:
- 제목: 굵은 산세리프 (Arial Bold, Helvetica)
- 본문: 깔끔한 산세리프 (Arial, Roboto)
- 코드: 고정폭 (Courier New, Consolas)

**레이아웃**:
- 각 슬라이드에 아이콘/이모지 사용 (시각적 흥미)
- 코드는 하이라이트 처리
- 다이어그램은 큰 글씨로 (멀리서도 보이게)

**애니메이션**:
- 최소한으로 사용 (집중력 유지)
- 데이터 흐름은 화살표 애니메이션 추천

---

## 🎤 발표 스크립트 예시

**오프닝**:
> "안녕하세요. MemeFusion 프로젝트를 소개하겠습니다.
> 여러분은 밈을 자주 사용하시나요? 그런데 자신의 얼굴을 밈에 넣고 싶었던 적은 없으신가요?
> MemeFusion은 AI를 사용해 원클릭으로 여러분의 얼굴을 유명 밈에 넣어드립니다."

**기술 설명**:
> "이 시스템은 4개의 전문화된 에이전트로 구성되어 있습니다.
> 첫 번째, Selector Agent는 사용자 힌트를 받아 적절한 템플릿을 선택합니다.
> 두 번째, Locator Agent는 템플릿에서 교체할 얼굴을 찾습니다.
> 세 번째, FaceSwap Agent가 InsightFace를 사용해 실제로 얼굴을 교체합니다.
> 마지막으로 Finalizer Agent가 자막과 워터마크를 추가합니다."

**시연 시작**:
> "이제 실제로 작동하는 것을 보여드리겠습니다.
> 제 사진을 업로드하고... 'funny' 힌트를 선택합니다.
> 자막은 'When you understand AI agents'라고 입력하겠습니다.
> 버튼을 클릭하면... (대기) ...
> 보시다시피 제 얼굴이 밈에 자연스럽게 합성되었습니다!"

**마무리**:
> "MemeFusion은 단순한 얼굴 교체를 넘어, 
> Multi-Agent 협업을 통해 복잡한 작업을 단계별로 처리하는 시스템입니다.
> 감사합니다. 질문 받겠습니다!"

---

## 📝 예상 질문 & 답변

**Q1: 얼굴 인식 정확도는?**
> A: InsightFace의 RetinaFace를 사용하며, 정면 얼굴의 경우 95% 이상의 검출률을 보입니다.
> 측면이나 가려진 얼굴은 정확도가 낮아질 수 있습니다.

**Q2: 처리 시간을 더 줄일 수 있나?**
> A: GPU를 사용하면 3-10초에서 1-3초로 단축됩니다.
> 또한 모델 최적화(TensorRT 등)나 배치 처리로 개선 가능합니다.

**Q3: 다른 사람 얼굴을 무단으로 사용하면?**
> A: 워터마크와 함께 사용 가이드라인을 제공하며,
> 실제 서비스 시에는 사용자 동의 확인 절차가 필요합니다.

**Q4: LangChain을 왜 사용했나?**
> A: 각 에이전트를 독립적으로 개발하고 테스트할 수 있으며,
> 파이프라인을 쉽게 수정하거나 확장할 수 있기 때문입니다.

**Q5: 실시간 처리가 가능한가?**
> A: 현재는 3-10초 소요되지만, GPU + 모델 최적화 시
> 실시간(< 1초) 처리도 가능합니다.

---

## 🏆 가점 요소 (MCP/A2A 시연)

**MCP 시연** (시간이 있다면):
1. 별도 MCP 서버 실행 중임을 보여주기
2. Selector Agent가 HTTP 요청하는 로그
3. 추천 템플릿 목록 받아오는 과정

**A2A 시연**:
1. FaceSwap Agent가 QualityChecker에게 검증 요청
2. 유사도 점수 받아오기
3. 낮은 점수 시 재시도 로직

---

좋은 발표 되세요! 🎭✨

