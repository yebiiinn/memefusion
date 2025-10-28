# MemeFusion Quick Start Guide 🚀

이 가이드는 MemeFusion을 빠르게 실행하기 위한 단계별 설명입니다.

## 📋 필요 조건

- Python 3.8 이상
- 5GB 이상의 디스크 공간 (AI 모델 포함)
- (권장) GPU가 있으면 더 빠름

## 🎯 5분 안에 시작하기

### 1. 프로젝트 디렉토리로 이동

```bash
cd memefusion
```

### 2. 자동 설치 (macOS/Linux)

```bash
chmod +x setup.sh
./setup.sh
```

또는 수동 설치:

```bash
# 가상환경 생성
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 패키지 설치
pip install -r requirements.txt

# 디렉토리 생성
mkdir -p data/templates outputs
```

### 3. 밈 템플릿 추가

**중요**: 프로그램이 작동하려면 최소 1개 이상의 템플릿 이미지가 필요합니다!

#### 옵션 A: 자신의 사진 사용 (권장)

```bash
# 얼굴이 명확히 보이는 사진을 templates 폴더에 복사
cp ~/Pictures/my_photo.jpg data/templates/test_template.jpg
```

#### 옵션 B: 인터넷에서 밈 다운로드

1. https://knowyourmeme.com/ 또는 https://imgflip.com/memetemplates 방문
2. 원하는 밈 이미지 다운로드
3. `data/templates/` 폴더에 저장
4. 파일명 예시: `distracted_boyfriend.jpg`, `surprised_pikachu.png`

#### 옵션 C: 테스트용 플레이스홀더 생성

```bash
python scripts/create_test_template.py
```

**주의**: 이 방법은 단순한 그림을 생성하므로 얼굴 인식이 안 될 수 있습니다.

### 4. 백엔드 서버 시작

**터미널 1**:
```bash
chmod +x run_backend.sh
./run_backend.sh
```

또는:
```bash
source .venv/bin/activate
uvicorn backend.main:app --reload --port 8000
```

서버가 시작되면 다음 메시지가 표시됩니다:
```
🚀 MemeFusion API Starting...
API docs: http://127.0.0.1:8000/docs
```

### 5. 프론트엔드 시작

**터미널 2** (새 터미널 열기):
```bash
chmod +x run_frontend.sh
./run_frontend.sh
```

또는:
```bash
source .venv/bin/activate
streamlit run app/app.py
```

브라우저가 자동으로 열립니다: http://localhost:8501

## 🎭 사용 방법

1. **사진 업로드**: 얼굴이 명확히 보이는 사진 선택
2. **스타일 선택**: 
   - Auto 모드: 분위기 선택 (funny, serious, etc.)
   - Manual 모드: 특정 템플릿 선택
3. **자막 추가** (선택): 원하는 텍스트 입력
4. **Create MemeFusion!** 버튼 클릭
5. 결과를 기다립니다 (3-10초)
6. 완성된 밈 다운로드!

## 🔍 API 문서 확인

백엔드가 실행 중일 때:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🧪 테스트 실행

```bash
# 전체 테스트
pytest tests/ -v

# 특정 테스트만
pytest tests/test_swap.py::TestFaceSwap::test_selector_basic -v
```

## ⚠️ 첫 실행 시 주의사항

### 모델 자동 다운로드

첫 실행 시 InsightFace 모델이 자동으로 다운로드됩니다:
- buffalo_l 모델 (~300MB)
- inswapper_128.onnx (~500MB)

총 ~800MB가 다운로드되므로 시간이 걸릴 수 있습니다.

### 다운로드 위치

모델은 다음 위치에 캐시됩니다:
- macOS/Linux: `~/.insightface/`
- Windows: `C:\Users\<username>\.insightface\`

### CPU vs GPU

- **CPU 모드**: 기본 설정, 모든 컴퓨터에서 작동 (느림, 3-10초)
- **GPU 모드**: CUDA 설정 시 더 빠름 (1-3초)

GPU 모드 활성화 (CUDA 설치 필요):
```python
# tools/insight_loader.py에서 수정
app.prepare(ctx_id=0, det_size=(640, 640))  # 0 = GPU
```

## 🐛 문제 해결

### "No face found in template"

→ 템플릿 이미지에 명확한 얼굴이 없습니다. 다른 이미지를 사용하세요.

### "No face found in user image"

→ 업로드한 사진에서 얼굴을 찾을 수 없습니다. 정면 사진을 사용하세요.

### "Connection refused" (Streamlit에서)

→ 백엔드 서버가 실행 중인지 확인하세요.

### 모델 다운로드 실패

```bash
# 수동으로 모델 다운로드 시도
python -c "from tools.insight_loader import load_insight; load_insight()"
```

### 패키지 설치 오류

```bash
# 특정 패키지 문제 시
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt --no-cache-dir
```

### M1/M2 Mac에서 onnxruntime 오류

```bash
pip uninstall onnxruntime
pip install onnxruntime-silicon  # Apple Silicon 전용
```

## 📊 예상 처리 시간

| 단계 | 소요 시간 |
|------|----------|
| 템플릿 선택 | < 0.1초 |
| 얼굴 검출 | 0.5-1초 |
| 얼굴 교체 | 2-5초 (CPU) / 0.5-1초 (GPU) |
| 최종 마무리 | 0.5초 |
| **총합** | **3-10초** (CPU) |

## 🎨 템플릿 커스터마이징

### 힌트 추가

`agents/selector.py`에서 새 힌트 추가:

```python
BASIC_TEMPLATES = {
    "funny": "distracted_boyfriend",
    "my_custom": "my_template_id",  # 추가
}
```

### 새 템플릿 추가

1. 이미지를 `data/templates/`에 복사
2. 파일명을 템플릿 ID로 설정
3. 자동으로 인식됨 (재시작 불필요)

## 📚 더 알아보기

- [전체 README](README.md) - 상세 설명
- [에이전트 정의](docs/agent_definition.md) - 아키텍처 이해
- [템플릿 가이드](data/templates/README.md) - 템플릿 추가 방법

## 🎉 성공!

이제 MemeFusion을 사용할 준비가 되었습니다!

문제가 있으면:
1. 터미널 출력 확인
2. 로그 메시지 읽기
3. 위의 문제 해결 섹션 참조

즐거운 밈 제작 되세요! 🎭✨

