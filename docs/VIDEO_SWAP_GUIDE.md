# 동영상 얼굴 교체 가이드 🎬

MemeFusion의 동영상 얼굴 교체 기능 사용 가이드입니다.

## 📋 목차

1. [개요](#개요)
2. [필수 준비물](#필수-준비물)
3. [사용 방법](#사용-방법)
4. [API 사용법](#api-사용법)
5. [Python 스크립트 사용법](#python-스크립트-사용법)
6. [문제 해결](#문제-해결)

---

## 개요

동영상 얼굴 교체 기능은 10초 이하의 짧은 동영상에서 얼굴을 밈 템플릿의 얼굴로 교체합니다.

### 특징
- ✅ 프레임별 얼굴 교체
- ✅ 오디오 보존
- ✅ 다양한 형식 지원 (MP4, MOV, AVI)
- ✅ 진행률 표시

### 제약사항
- ⚠️ 최대 10초 길이
- ⚠️ 처리 시간이 오래 걸림 (10초 → 5-10분)
- ⚠️ 명확한 정면 얼굴 필요

---

## 필수 준비물

### 1. ffmpeg 설치

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt-get install ffmpeg
```

**Windows:**
1. https://ffmpeg.org/download.html 에서 다운로드
2. PATH 환경 변수에 추가

### 2. Python 패키지 설치

```bash
pip install -r requirements.txt
```

새로 추가된 패키지:
- `ffmpeg-python`: 동영상/오디오 처리
- `tqdm`: 진행률 표시

### 3. 확인

```bash
# ffmpeg 설치 확인
ffmpeg -version

# Python 패키지 확인
python -c "import ffmpeg; import tqdm; print('OK')"
```

---

## 사용 방법

### 방법 1: Streamlit UI (추천)

1. **백엔드 서버 시작**
   ```bash
   ./run_backend.sh
   # 또는
   uvicorn backend.main:app --reload --port 8000
   ```

2. **프론트엔드 시작**
   ```bash
   ./run_frontend.sh
   # 또는
   streamlit run app/app.py
   ```

3. **브라우저에서 사용**
   - http://localhost:8501 접속
   - "🎬 Video Swap" 탭 클릭
   - 동영상 업로드 (10초 이하)
   - 템플릿 선택
   - "Create Video MemeFusion!" 클릭
   - 처리 완료 후 다운로드

### 방법 2: Python 스크립트

```bash
python test_video_swap.py <동영상 파일> <템플릿 이미지> [-o 출력파일]
```

**예시:**
```bash
# 기본 사용
python test_video_swap.py my_video.mp4 data/templates/template1.jpg

# 출력 경로 지정
python test_video_swap.py input.mp4 template.jpg -o result.mp4
```

### 방법 3: Python 코드에서 직접 호출

```python
from agents.video_pipeline import simple_video_swap

# 간단한 호출
simple_video_swap(
    "input_video.mp4",
    "data/templates/template.jpg",
    "output_video.mp4"
)
```

**고급 사용:**
```python
from agents.video_pipeline import VideoFaceSwapPipeline

pipeline = VideoFaceSwapPipeline()

result = pipeline.process_video(
    video_path="input.mp4",
    template_path="template.jpg",
    output_path="output.mp4",
    progress_callback=lambda curr, total: print(f"{curr}/{total}")
)

print(f"처리 완료: {result['output_path']}")
print(f"총 프레임: {result['total_frames']}")
print(f"FPS: {result['fps']}")
```

---

## API 사용법

### 엔드포인트

**POST** `/swap_video/`

### 요청

**Form Data:**
- `video` (파일, 필수): 동영상 파일 (MP4/MOV/AVI)
- `template_id` (문자열, 선택): 템플릿 ID (기본값: "auto")
- `meme_template` (파일, 선택): 커스텀 템플릿 이미지

### 응답

```json
{
  "success": true,
  "result_path": "/absolute/path/to/result.mp4",
  "template_id": "distracted_boyfriend",
  "message": "동영상 얼굴 교체 완료!",
  "total_frames": 300,
  "processed_frames": 300,
  "duration": 10.0,
  "fps": 30.0,
  "resolution": "1920x1080",
  "has_audio": true
}
```

### cURL 예시

```bash
curl -X POST http://localhost:8000/swap_video/ \
  -F "video=@my_video.mp4" \
  -F "template_id=distracted_boyfriend"
```

### Python requests 예시

```python
import requests

with open("my_video.mp4", "rb") as video_file:
    files = {"video": video_file}
    data = {"template_id": "distracted_boyfriend"}
    
    response = requests.post(
        "http://localhost:8000/swap_video/",
        files=files,
        data=data,
        timeout=3600
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"결과: {result['result_path']}")
    else:
        print(f"오류: {response.status_code}")
```

---

## Python 스크립트 사용법

### test_video_swap.py

동영상 얼굴 교체를 명령줄에서 테스트할 수 있는 스크립트입니다.

#### 기본 사용법

```bash
python test_video_swap.py <동영상> <템플릿> [옵션]
```

#### 옵션

- `-o, --output`: 출력 파일 경로 지정
- `--sample`: 샘플 테스트 모드 (미구현)
- `-h, --help`: 도움말 표시

#### 예시

```bash
# 1. 기본 사용 (outputs/ 폴더에 자동 저장)
python test_video_swap.py my_video.mp4 data/templates/template1.jpg

# 2. 출력 경로 지정
python test_video_swap.py input.mp4 template.jpg -o custom_output.mp4

# 3. 상대 경로 사용
python test_video_swap.py ./videos/test.mp4 ./templates/meme.jpg

# 4. 도움말 보기
python test_video_swap.py --help
```

#### 출력 예시

```
==========================================================
동영상 얼굴 교체 테스트 시작
==========================================================
입력 동영상: my_video.mp4
템플릿: data/templates/template1.jpg
출력: outputs/test_result_my_video.mp4
==========================================================

[1/5] 프레임 추출 중...
✓ 300개 프레임 추출 완료
  - 해상도: 1920x1080
  - FPS: 30.0
  - 길이: 10.00초

[2/5] 오디오 추출 중...
✓ 오디오 추출 완료: outputs/test_result_my_video_audio.aac

[3/5] 템플릿 얼굴 검출 중...
✓ 템플릿 얼굴 검출 완료

[4/5] 프레임별 얼굴 교체 중... (총 300개)
프레임 처리: 100%|██████████| 300/300 [05:23<00:00,  1.08s/frame]
✓ 300개 프레임 처리 완료

[5/5] 동영상 합성 중...
✓ 동영상 합성 완료: outputs/test_result_my_video.mp4

==========================================================
✅ 테스트 성공!
==========================================================
결과 파일: outputs/test_result_my_video.mp4
총 프레임: 300
처리된 프레임: 300
길이: 10.00초
FPS: 30.0
해상도: 1920x1080
오디오: 있음
==========================================================
```

---

## 문제 해결

### 1. ffmpeg 오류

**증상:**
```
FileNotFoundError: ffmpeg를 찾을 수 없습니다.
```

**해결:**
```bash
# ffmpeg 설치 확인
ffmpeg -version

# macOS
brew install ffmpeg

# Ubuntu
sudo apt-get install ffmpeg
```

### 2. 동영상이 너무 김

**증상:**
```
ValueError: 동영상이 너무 깁니다 (최대 10.0초, 현재 15.3초)
```

**해결:**
- 동영상을 10초 이하로 편집
- 또는 코드에서 제한 변경:
  ```python
  # agents/video_processor.py
  def validate_video(self, video_path: str, max_duration: float = 20.0):  # 20초로 변경
  ```

### 3. 처리 시간이 너무 오래 걸림

**원인:**
- CPU만 사용 중 (GPU 미사용)
- 동영상 해상도가 높음
- FPS가 높음 (60fps 등)

**해결:**

1. **GPU 사용 (NVIDIA)**
   ```bash
   pip uninstall onnxruntime
   pip install onnxruntime-gpu
   ```

2. **해상도 다운스케일**
   - 처리 전 해상도를 줄임 (예: 1080p → 720p)

3. **프레임 스킵** (구현 필요)
   - 30fps → 15fps로 처리 후 보간

### 4. 메모리 부족

**증상:**
```
MemoryError: Unable to allocate array
```

**해결:**
- 더 짧은 동영상 사용
- 해상도 낮춤
- 스트리밍 방식으로 처리 (현재 구현됨)

### 5. 얼굴 검출 실패

**증상:**
- 원본 프레임이 그대로 출력됨
- 경고 메시지: "프레임 X: 얼굴 없음"

**해결:**
- 정면 얼굴이 명확한 동영상 사용
- 조명이 좋은 환경에서 촬영
- 얼굴이 너무 작거나 크지 않게

### 6. 오디오 동기화 문제

**증상:**
- 오디오와 영상이 어긋남

**해결:**
- ffmpeg 재설치
- 원본 동영상의 FPS 확인
- 처리 시 FPS 유지 확인

### 7. API 타임아웃

**증상:**
```
requests.exceptions.Timeout: Request timed out
```

**해결:**
```python
# 타임아웃 시간 늘리기
response = requests.post(
    url,
    files=files,
    data=data,
    timeout=7200  # 2시간
)
```

---

## 성능 최적화 팁

### 1. 동영상 준비
- 해상도: 720p 권장 (1080p는 느림)
- FPS: 24-30 권장
- 길이: 5초 이하 권장

### 2. 환경 설정
- GPU 사용 (NVIDIA CUDA)
- SSD 사용 (HDD보다 빠름)
- 충분한 RAM (8GB 이상)

### 3. 예상 처리 시간

| 동영상 | CPU (4코어) | GPU (GTX 1060) |
|--------|-------------|----------------|
| 5초, 720p, 30fps | 2-3분 | 30-60초 |
| 10초, 1080p, 30fps | 8-12분 | 2-3분 |
| 10초, 4K, 60fps | 40-60분 | 10-15분 |

---

## 다음 단계

### Phase 2 최적화 (선택)

현재는 Phase 1 MVP입니다. 더 빠른 처리를 원한다면:

1. **얼굴 추적 구현**
   - `agents/frame_optimizer.py` 추가
   - 재검출 최소화

2. **배치 처리**
   - GPU에서 여러 프레임 동시 처리

3. **프레임 스킵**
   - 30fps → 15fps 처리 후 보간

4. **시간적 스무딩**
   - 프레임 간 부드러운 전환

자세한 내용은 `docs/VIDEO_EXTENSION_PLAN.md` 참조

---

## 지원

- 이슈: GitHub Issues
- 문서: `docs/` 폴더
- 계획서: `docs/VIDEO_EXTENSION_PLAN.md`

---

**MemeFusion Video Swap** - Transform faces in your videos! 🎬✨

