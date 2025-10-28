# 동영상 얼굴 교체 빠른 시작 가이드 🎬

MemeFusion에 동영상 얼굴 교체 기능이 추가되었습니다! 5분 안에 시작하는 방법을 알려드립니다.

## ✅ 준비물 체크리스트

- [ ] Python 3.8 이상
- [ ] 가상환경 활성화
- [ ] ffmpeg 설치 ⭐ **중요!**
- [ ] 10초 이하 동영상 파일
- [ ] 밈 템플릿 이미지 (또는 기본 템플릿 사용)

## 🚀 1분 설치

### 1. ffmpeg 설치 (필수!)

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt-get install ffmpeg
```

**Windows:**
https://ffmpeg.org/download.html 에서 다운로드 후 PATH에 추가

**확인:**
```bash
ffmpeg -version
```

### 2. Python 패키지 업데이트

```bash
pip install -r requirements.txt
```

새로 추가된 패키지:
- `ffmpeg-python` - 동영상/오디오 처리
- `tqdm` - 진행률 표시

## 🎬 사용 방법

### 방법 1: Streamlit UI (가장 쉬움!)

1. **서버 시작**
   ```bash
   # 터미널 1: 백엔드
   ./run_backend.sh
   
   # 터미널 2: 프론트엔드
   ./run_frontend.sh
   ```

2. **브라우저에서 사용**
   - http://localhost:8501 접속
   - **"🎬 Video Swap"** 탭 클릭
   - 동영상 업로드
   - 템플릿 선택
   - "Create Video MemeFusion!" 클릭
   - ☕ 커피 한 잔 하면서 기다리기 (5-10분)

### 방법 2: 명령줄 (빠른 테스트)

```bash
python test_video_swap.py <동영상 파일> <템플릿 이미지>
```

**예시:**
```bash
# 1. 기본 사용
python test_video_swap.py my_video.mp4 data/templates/template1.jpg

# 2. 출력 파일 지정
python test_video_swap.py input.mp4 template.jpg -o result.mp4
```

### 방법 3: Python 코드

```python
from agents.video_pipeline import simple_video_swap

# 한 줄로 끝!
simple_video_swap(
    "my_video.mp4",
    "data/templates/template.jpg",
    "output.mp4"
)
```

## 📝 예시 시나리오

### 시나리오 1: 내 얼굴로 밈 만들기

```bash
# 1. 짧은 동영상 촬영 (5초, 정면, 웃는 얼굴)
# 2. 명령 실행
python test_video_swap.py selfie_video.mp4 data/templates/distracted_boyfriend.jpg

# 3. 결과 확인
# outputs/test_result_selfie_video.mp4
```

### 시나리오 2: 커스텀 템플릿 사용

```bash
# 내가 좋아하는 밈 이미지 다운로드
# → my_meme.jpg

python test_video_swap.py my_video.mp4 my_meme.jpg -o custom_result.mp4
```

## 🎯 팁과 트릭

### ✅ 최고의 결과를 위한 팁

1. **동영상 준비**
   - ✅ 5-10초 길이
   - ✅ 정면 얼굴
   - ✅ 밝은 조명
   - ✅ 720p 해상도 (1080p는 느림)

2. **템플릿 선택**
   - ✅ 명확한 얼굴이 있는 이미지
   - ✅ 정면 또는 살짝 옆모습
   - ✅ 고해상도 이미지

3. **처리 시간 단축**
   - ✅ 짧은 동영상 사용
   - ✅ 낮은 해상도 (720p)
   - ✅ GPU 사용 (NVIDIA)

### ⚠️ 피해야 할 것

- ❌ 10초 넘는 동영상 (에러 발생)
- ❌ 여러 사람이 나오는 동영상 (첫 번째 얼굴만 교체)
- ❌ 측면/뒷모습 (얼굴 검출 실패)
- ❌ 너무 어두운 동영상
- ❌ 4K 초고화질 (처리 시간 폭증)

## ⏱️ 예상 처리 시간

| 동영상 사양 | CPU (4코어) | GPU (GTX 1060) |
|-----------|-------------|----------------|
| 5초, 720p | 2-3분 ⭐ 추천 | 30-60초 |
| 10초, 720p | 5-6분 | 1-2분 |
| 10초, 1080p | 10-12분 | 3-4분 |
| 10초, 4K | 🚫 비추천 | 15분+ |

## 🐛 문제 해결

### 문제 1: "ffmpeg를 찾을 수 없습니다"

**해결:**
```bash
# 설치 확인
ffmpeg -version

# 안 되면 재설치
brew install ffmpeg  # macOS
```

### 문제 2: "동영상이 너무 깁니다"

**해결:**
- 동영상 편집으로 10초 이하로 자르기
- 또는 iMovie, FFmpeg 등으로 편집

```bash
# ffmpeg로 자르기 (0초부터 10초까지)
ffmpeg -i input.mp4 -ss 0 -t 10 output_10s.mp4
```

### 문제 3: 처리가 너무 느림

**해결:**

1. **해상도 낮추기**
   ```bash
   # 720p로 변환
   ffmpeg -i input.mp4 -vf scale=1280:720 output_720p.mp4
   python test_video_swap.py output_720p.mp4 template.jpg
   ```

2. **GPU 사용** (NVIDIA 카드 있는 경우)
   ```bash
   pip uninstall onnxruntime
   pip install onnxruntime-gpu
   ```

### 문제 4: "얼굴을 찾을 수 없습니다"

**해결:**
- 정면 얼굴이 나오는 부분 사용
- 밝은 조명에서 촬영
- 얼굴이 너무 작지 않게

## 📚 더 알아보기

- **상세 가이드**: `docs/VIDEO_SWAP_GUIDE.md`
- **기술 계획서**: `docs/VIDEO_EXTENSION_PLAN.md`
- **API 문서**: http://localhost:8000/docs (서버 실행 후)

## 🎉 성공 예시

```bash
$ python test_video_swap.py test.mp4 data/templates/template1.jpg

==========================================================
동영상 얼굴 교체 테스트 시작
==========================================================
입력 동영상: test.mp4
템플릿: data/templates/template1.jpg
출력: outputs/test_result_test.mp4
==========================================================

[1/5] 프레임 추출 중...
✓ 150개 프레임 추출 완료

[2/5] 오디오 추출 중...
✓ 오디오 추출 완료

[3/5] 템플릿 얼굴 검출 중...
✓ 템플릿 얼굴 검출 완료

[4/5] 프레임별 얼굴 교체 중... (총 150개)
프레임 처리: 100%|██████████| 150/150 [02:30<00:00,  1.00s/frame]
✓ 150개 프레임 처리 완료

[5/5] 동영상 합성 중...
✓ 동영상 합성 완료

==========================================================
✅ 테스트 성공!
==========================================================
결과 파일: outputs/test_result_test.mp4
총 프레임: 150
처리된 프레임: 150
길이: 5.00초
FPS: 30.0
해상도: 1280x720
오디오: 있음
==========================================================

✨ 모든 테스트가 완료되었습니다!
```

## 🚀 다음 단계

1. ✅ 기본 동영상 교체 테스트
2. 🎨 다양한 템플릿 시도
3. 🎬 창의적인 동영상 만들기
4. 📤 결과 공유 (윤리적으로!)

---

**Happy Video Swapping! 🎬✨**

질문이나 문제가 있으면 `docs/VIDEO_SWAP_GUIDE.md`의 문제 해결 섹션을 확인하세요!

