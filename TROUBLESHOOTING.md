# MemeFusion Troubleshooting Guide 🔧

일반적인 문제와 해결 방법을 정리한 가이드입니다.

## 목차

1. [설치 문제](#설치-문제)
2. [실행 문제](#실행-문제)
3. [얼굴 인식 문제](#얼굴-인식-문제)
4. [성능 문제](#성능-문제)
5. [API 문제](#api-문제)
6. [기타 문제](#기타-문제)

---

## 설치 문제

### ❌ `pip install` 실패

**증상**: `pip install -r requirements.txt` 실행 시 오류

**원인**: Python 버전, pip 버전, 또는 시스템 의존성 문제

**해결 방법**:

```bash
# 1. pip 업그레이드
pip install --upgrade pip setuptools wheel

# 2. 캐시 삭제 후 재설치
pip install -r requirements.txt --no-cache-dir

# 3. 개별 패키지 설치 시도
pip install fastapi uvicorn streamlit
pip install pillow opencv-python numpy
pip install insightface onnxruntime
```

### ❌ InsightFace 설치 실패

**증상**: `ERROR: Could not build wheels for insightface`

**원인**: 컴파일러 또는 의존성 문제

**해결 방법**:

**macOS**:
```bash
# Xcode Command Line Tools 설치
xcode-select --install

# CMake 설치
brew install cmake
```

**Ubuntu/Linux**:
```bash
sudo apt-get update
sudo apt-get install build-essential cmake
sudo apt-get install libopencv-dev
```

**Windows**:
```bash
# Visual Studio Build Tools 설치 필요
# https://visualstudio.microsoft.com/downloads/
```

### ❌ onnxruntime 오류 (M1/M2 Mac)

**증상**: Apple Silicon Mac에서 onnxruntime 설치 실패

**해결 방법**:

```bash
# 일반 onnxruntime 제거
pip uninstall onnxruntime

# Apple Silicon 전용 버전 설치
pip install onnxruntime-silicon
```

---

## 실행 문제

### ❌ 백엔드 실행 실패: "ModuleNotFoundError"

**증상**: `uvicorn backend.main:app` 실행 시 모듈을 찾을 수 없음

**원인**: Python 경로 문제 또는 가상환경 미활성화

**해결 방법**:

```bash
# 1. 가상환경 활성화 확인
source .venv/bin/activate  # Mac/Linux
.venv\Scripts\activate     # Windows

# 2. 프로젝트 루트에서 실행
cd memefusion  # 프로젝트 루트로 이동
uvicorn backend.main:app --reload --port 8000

# 3. PYTHONPATH 설정
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
uvicorn backend.main:app --reload --port 8000
```

### ❌ 백엔드 실행 실패: "Address already in use"

**증상**: 포트 8000이 이미 사용 중

**해결 방법**:

```bash
# 1. 다른 포트 사용
uvicorn backend.main:app --reload --port 8001

# 2. 기존 프로세스 종료 (Mac/Linux)
lsof -ti:8000 | xargs kill -9

# 3. 기존 프로세스 종료 (Windows)
netstat -ano | findstr :8000
taskkill /PID <PID번호> /F
```

### ❌ Streamlit 실행 실패: "Connection refused"

**증상**: Streamlit 앱에서 백엔드 연결 실패

**원인**: 백엔드 서버가 실행되지 않음

**해결 방법**:

```bash
# 1. 백엔드가 실행 중인지 확인
curl http://localhost:8000/

# 2. 백엔드 실행 (별도 터미널)
./run_backend.sh

# 3. 포트 확인
# app/app.py에서 BACKEND_URL 확인
# BACKEND_URL = "http://127.0.0.1:8000"
```

---

## 얼굴 인식 문제

### ❌ "No face found in template"

**증상**: 템플릿 이미지에서 얼굴을 찾을 수 없음

**원인**: 템플릿 이미지에 명확한 얼굴이 없음

**해결 방법**:

1. **다른 템플릿 사용**: 명확한 얼굴이 있는 이미지로 교체
2. **이미지 품질 확인**:
   - 해상도: 최소 400x400 픽셀
   - 얼굴 크기: 전체 이미지의 20% 이상
   - 조명: 얼굴이 잘 보이는 밝은 이미지
   - 각도: 정면 또는 약간의 측면
3. **테스트 방법**:
   ```python
   from agents.locator import locate_main_face
   
   try:
       img, face = locate_main_face("data/templates/your_template.jpg")
       print("Face found!")
   except ValueError as e:
       print(f"Error: {e}")
   ```

### ❌ "No face found in user image"

**증상**: 업로드한 사진에서 얼굴을 찾을 수 없음

**원인**: 사용자 이미지에 명확한 얼굴이 없음

**해결 방법**:

1. **정면 사진 사용**: 얼굴이 정면으로 보이는 사진
2. **명확한 얼굴**: 마스크, 선글라스 등으로 가리지 않은 얼굴
3. **적절한 거리**: 너무 가깝거나 멀지 않은 얼굴
4. **좋은 조명**: 어둡거나 역광이 아닌 사진

**권장 사진**:
- ✅ 셀카, 증명사진 스타일
- ✅ 밝은 조명
- ✅ 정면 또는 약간 측면
- ❌ 측면 프로필
- ❌ 단체 사진 (여러 얼굴)
- ❌ 흐릿한 사진

### ❌ 얼굴 교체 결과가 부자연스러움

**증상**: 얼굴이 교체되었지만 어색함

**원인**: 
- 얼굴 각도 차이
- 조명 차이
- 얼굴 크기 차이

**해결 방법**:

1. **비슷한 각도의 사진 사용**: 템플릿과 비슷한 각도로 찍은 사진
2. **후처리 조정**: Finalizer에서 추가 처리 (향후 업데이트)
3. **다른 템플릿 시도**: 각 템플릿마다 결과가 다름

---

## 성능 문제

### ⏱ 처리 시간이 너무 오래 걸림

**증상**: 얼굴 교체에 30초 이상 소요

**원인**: CPU 모드에서 실행 중이거나 시스템 리소스 부족

**해결 방법**:

**1. GPU 사용 (CUDA 설치 필요)**:
```python
# tools/insight_loader.py 수정
app.prepare(ctx_id=0, det_size=(640, 640))  # 0 = GPU, -1 = CPU
```

**2. 이미지 크기 줄이기**:
```python
# 백엔드 API 호출 시 max_size 조정
max_size = 512  # 기본값 1024에서 줄이기
```

**3. 시스템 리소스 확인**:
```bash
# CPU 사용률 확인
top  # Mac/Linux
taskmgr  # Windows

# 메모리 확인
free -h  # Linux
```

### 💾 메모리 부족

**증상**: "Out of memory" 오류

**해결 방법**:

1. **이미지 크기 제한**: 큰 이미지는 리사이즈
2. **배치 처리 제한**: 한 번에 하나씩만 처리
3. **모델 언로드**: 사용하지 않을 때 모델 메모리 해제

---

## API 문제

### ❌ API 응답: 500 Internal Server Error

**증상**: `/swap` API 호출 시 500 오류

**원인**: 백엔드에서 예외 발생

**해결 방법**:

1. **백엔드 로그 확인**:
   ```bash
   # 터미널에서 백엔드 실행 중인 창 확인
   # 오류 메시지와 스택 트레이스 확인
   ```

2. **디버그 모드 실행**:
   ```bash
   uvicorn backend.main:app --reload --log-level debug
   ```

3. **일반적인 원인**:
   - 템플릿 파일 없음
   - 얼굴 검출 실패
   - 모델 로드 실패

### ❌ CORS 오류

**증상**: 브라우저 콘솔에 "CORS policy" 오류

**원인**: Cross-Origin 요청 차단

**해결 방법**:

`backend/main.py`에서 CORS 설정 확인:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 개발 시에는 * 허용
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 기타 문제

### ❌ 모델 다운로드 실패

**증상**: `inswapper_128.onnx` 자동 다운로드 실패

**원인**: 네트워크 문제 또는 GitHub 연결 실패

**해결 방법**:

**1. 재시도**:
```python
python -c "from tools.insight_loader import load_insight; load_insight()"
```

**2. 수동 다운로드**:
```bash
# 모델 파일 수동 다운로드
mkdir -p ~/.insightface/models/buffalo_l
mkdir -p ~/.insightface/models/inswapper_128

# GitHub에서 다운로드
# https://github.com/deepinsight/insightface/releases
```

**3. 프록시 설정** (필요 시):
```bash
export HTTP_PROXY=http://proxy.example.com:8080
export HTTPS_PROXY=http://proxy.example.com:8080
```

### ❌ 테스트 실패

**증상**: `pytest` 실행 시 테스트 실패

**원인**: 의존성 또는 환경 문제

**해결 방법**:

```bash
# 1. pytest 재설치
pip install --upgrade pytest

# 2. 특정 테스트만 실행
pytest tests/test_swap.py::TestFaceSwap::test_selector_basic -v

# 3. 실패한 테스트 건너뛰기
pytest tests/ -k "not slow" -v
```

### ❌ "Permission denied" 오류

**증상**: 스크립트 실행 시 권한 오류

**해결 방법**:

```bash
# 실행 권한 부여
chmod +x setup.sh
chmod +x run_backend.sh
chmod +x run_frontend.sh
chmod +x verify_setup.py
```

### ❌ 환경 변수 로드 안 됨

**증상**: `.env` 파일의 설정이 적용되지 않음

**해결 방법**:

1. **파일 위치 확인**: 프로젝트 루트에 `.env` 파일 존재 확인
2. **파일 형식 확인**:
   ```
   BACKEND_HOST=127.0.0.1
   BACKEND_PORT=8000
   # 주석은 #으로 시작
   ```
3. **python-dotenv 설치 확인**:
   ```bash
   pip install python-dotenv
   ```

---

## 디버깅 팁

### 로그 레벨 조정

```python
# 더 자세한 로그 출력
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 단계별 디버깅

```python
# agents/pipeline.py에서 각 단계 확인
def run_pipeline(user_path, user_hint, caption):
    print(f"Step 1: user_path={user_path}, hint={user_hint}")
    template_id = select_template(user_hint)
    print(f"Step 2: template_id={template_id}")
    # ... 계속
```

### InsightFace 상태 확인

```python
from tools.insight_loader import load_insight

app, swapper = load_insight()
print(f"FaceAnalysis loaded: {app is not None}")
print(f"Swapper loaded: {swapper is not None}")
```

### 이미지 저장해서 확인

```python
# 중간 결과 저장
swapped_img.save("debug_swapped.png")
print("Saved debug_swapped.png for inspection")
```

---

## 여전히 문제가 해결되지 않나요?

### 1. Setup Verification 실행

```bash
python verify_setup.py
```

### 2. 로그 파일 확인

- 백엔드 터미널 출력
- Streamlit 터미널 출력
- 브라우저 개발자 도구 (F12) 콘솔

### 3. 문서 참조

- [README.md](README.md) - 전체 개요
- [QUICKSTART.md](QUICKSTART.md) - 빠른 시작
- [docs/agent_definition.md](docs/agent_definition.md) - 상세 설명

### 4. 이슈 보고

GitHub Issues에 다음 정보와 함께 보고:
- OS 및 Python 버전
- 오류 메시지 (전체 스택 트레이스)
- 재현 단계
- 시도한 해결 방법

---

**Good luck! 🎭**

