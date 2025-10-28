# 동영상 얼굴 교체 확장 계획 🎬

## 📋 프로젝트 개요

기존 정적 이미지 얼굴 교체 시스템을 확장하여 10초 이하의 짧은 동영상에서 얼굴을 밈 템플릿 얼굴로 교체하는 기능 추가

## 🎯 핵심 아이디어

### 방법 1: 프레임별 처리 (Frame-by-Frame)
**가장 직관적이고 구현이 쉬운 방법**

```
입력 동영상 (10초, 30fps = 300프레임)
    ↓
프레임 추출 (OpenCV VideoCapture)
    ↓
각 프레임마다 기존 얼굴 교체 로직 적용
    ↓
처리된 프레임들을 다시 동영상으로 합성 (OpenCV VideoWriter)
    ↓
원본 오디오 합성 (ffmpeg)
    ↓
결과 동영상 출력
```

**장점**:
- 기존 코드 재사용 가능
- 구현이 간단함
- 각 프레임의 품질 보장

**단점**:
- 처리 시간이 오래 걸림 (300프레임 × 각 2-3초 = 10-15분)
- 프레임 간 일관성 문제 (얼굴이 깜빡이거나 떨릴 수 있음)

---

### 방법 2: 최적화된 프레임별 처리 (Optimized Frame Processing)
**성능 개선 버전**

```
입력 동영상
    ↓
프레임 추출 + 얼굴 추적
    ↓
첫 프레임에서 얼굴 검출 및 특징 추출 (캐싱)
    ↓
이후 프레임은 추적만 수행 (검출 스킵)
    ↓
배치 처리 (여러 프레임 동시 처리)
    ↓
시간적 스무딩 (Temporal Smoothing) 적용
    ↓
동영상 합성
```

**최적화 기법**:

1. **얼굴 추적 (Face Tracking)**
   - 첫 프레임: 전체 얼굴 검출
   - 이후 프레임: 이전 위치 기반 추적 (더 빠름)
   - 5-10프레임마다 재검출로 정확도 보정

2. **배치 처리 (Batch Processing)**
   - GPU 사용 시 여러 프레임 동시 처리
   - 멀티프로세싱으로 CPU 병렬 처리

3. **프레임 간 보간 (Temporal Smoothing)**
   - 얼굴 위치/크기 스무딩
   - 깜빡임 방지
   - 자연스러운 전환

4. **스마트 샘플링**
   - 30fps → 15fps로 처리 후 보간
   - 정적인 장면은 스킵

**장점**:
- 처리 시간 50-70% 단축
- 프레임 간 일관성 향상
- 품질 유지

**단점**:
- 구현 복잡도 증가
- 추적 실패 시 처리 필요

---

### 방법 3: 실시간 스트리밍 처리 (Real-time Streaming)
**고급 방법 - 추후 확장용**

```
웹캠 또는 동영상 스트림
    ↓
실시간 프레임 읽기
    ↓
경량화 모델 사용 (TensorRT, ONNX Runtime)
    ↓
프레임 스킵 + 보간
    ↓
실시간 재생
```

---

## 🛠 기술 스택 및 라이브러리

### 동영상 처리
```python
# 필수 라이브러리
opencv-python       # 프레임 추출/합성
ffmpeg-python       # 오디오 처리, 고급 동영상 조작
moviepy            # 동영상 편집 (대안)
```

### 성능 최적화
```python
# 선택적 라이브러리
multiprocessing    # CPU 병렬 처리
concurrent.futures # 스레드풀
onnxruntime-gpu    # GPU 가속 (이미 사용 중)
torch              # 배치 처리 (필요 시)
```

### 얼굴 추적
```python
# 추적 라이브러리
dlib               # 상관 추적기
opencv-contrib     # 다양한 추적 알고리즘 (KCF, CSRT)
```

---

## 📐 아키텍처 설계

### 새로운 에이전트 추가

```
기존 4개 에이전트:
├── MemeSelector
├── FaceLocator
├── FaceSwap
└── Finalizer

신규 추가:
├── VideoProcessor Agent    # 동영상 전처리/후처리
└── FrameOptimizer Agent   # 프레임 최적화 및 추적
```

### VideoProcessor Agent 역할
- 동영상 → 프레임 추출
- 오디오 분리
- 프레임 → 동영상 합성
- 오디오 재합성

### FrameOptimizer Agent 역할
- 얼굴 추적 (첫 검출 후 이후 추적)
- 배치 처리 조율
- 시간적 스무딩
- 프레임 간 일관성 보장

---

## 💻 구현 단계별 계획

### Phase 1: MVP (Minimum Viable Product)
**목표**: 기본 동영상 얼굴 교체 작동

1. OpenCV로 프레임 추출
2. 각 프레임에 기존 FaceSwap 적용
3. 프레임 재합성
4. ffmpeg로 오디오 합성

**예상 소요**: 2-3일
**성능**: 10초 동영상 → 5-10분 처리

---

### Phase 2: 최적화
**목표**: 처리 시간 단축

1. 얼굴 추적 구현 (재검출 최소화)
2. 멀티프로세싱 배치 처리
3. 프레임 스킵 + 보간 옵션
4. GPU 최적화

**예상 소요**: 3-5일
**성능**: 10초 동영상 → 2-3분 처리

---

### Phase 3: 품질 개선
**목표**: 자연스러운 결과

1. 시간적 스무딩 (Temporal Smoothing)
2. 얼굴 경계 블렌딩 개선
3. 조명 일관성 유지
4. 깜빡임 방지

**예상 소요**: 2-3일

---

### Phase 4: UI/UX 개선
**목표**: 사용자 경험 향상

1. 진행률 표시
2. 미리보기 기능
3. 프레임 범위 선택
4. 처리 품질/속도 옵션

**예상 소요**: 1-2일

---

## 📝 코드 구조 예시

### 1. VideoProcessor Agent

```python
# agents/video_processor.py

import cv2
import ffmpeg
from pathlib import Path
from typing import List, Tuple
import numpy as np

class VideoProcessorAgent:
    """동영상 전처리 및 후처리 에이전트"""
    
    def extract_frames(self, video_path: str) -> Tuple[List[np.ndarray], dict]:
        """
        동영상에서 프레임 추출
        
        Returns:
            frames: 프레임 리스트
            metadata: fps, 해상도, 총 프레임 수 등
        """
        cap = cv2.VideoCapture(video_path)
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        frames = []
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            frames.append(frame)
        
        cap.release()
        
        metadata = {
            'fps': fps,
            'width': width,
            'height': height,
            'total_frames': total_frames,
            'duration': total_frames / fps
        }
        
        return frames, metadata
    
    def extract_audio(self, video_path: str, output_path: str):
        """동영상에서 오디오 추출"""
        try:
            (
                ffmpeg
                .input(video_path)
                .output(output_path, acodec='aac', audio_bitrate='128k')
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
        except ffmpeg.Error as e:
            print(f"오디오 추출 실패: {e.stderr.decode()}")
    
    def frames_to_video(
        self, 
        frames: List[np.ndarray], 
        output_path: str, 
        fps: float = 30.0,
        audio_path: str = None
    ):
        """프레임을 동영상으로 합성"""
        if not frames:
            raise ValueError("프레임이 비어있습니다")
        
        height, width = frames[0].shape[:2]
        
        # 임시 동영상 생성 (오디오 없음)
        temp_video = output_path.replace('.mp4', '_temp.mp4')
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(temp_video, fourcc, fps, (width, height))
        
        for frame in frames:
            out.write(frame)
        
        out.release()
        
        # 오디오 합성
        if audio_path and Path(audio_path).exists():
            try:
                video_stream = ffmpeg.input(temp_video)
                audio_stream = ffmpeg.input(audio_path)
                
                (
                    ffmpeg
                    .output(
                        video_stream, 
                        audio_stream, 
                        output_path,
                        vcodec='libx264',
                        acodec='aac',
                        strict='experimental'
                    )
                    .overwrite_output()
                    .run(capture_stdout=True, capture_stderr=True)
                )
                
                # 임시 파일 삭제
                Path(temp_video).unlink()
                
            except ffmpeg.Error as e:
                print(f"오디오 합성 실패: {e.stderr.decode()}")
                # 오디오 없는 버전 사용
                Path(temp_video).rename(output_path)
        else:
            # 오디오 없는 버전 사용
            Path(temp_video).rename(output_path)
```

---

### 2. FrameOptimizer Agent

```python
# agents/frame_optimizer.py

import cv2
import numpy as np
from typing import List, Optional
from collections import deque

class FrameOptimizerAgent:
    """프레임 최적화 및 일관성 유지 에이전트"""
    
    def __init__(self, smoothing_window: int = 5):
        """
        Args:
            smoothing_window: 스무딩에 사용할 프레임 윈도우 크기
        """
        self.smoothing_window = smoothing_window
        self.face_tracker = None
        self.bbox_history = deque(maxlen=smoothing_window)
    
    def init_tracker(self, frame: np.ndarray, bbox: tuple):
        """얼굴 추적기 초기화"""
        # CSRT 추적기 (정확하지만 느림) 또는 KCF (빠르지만 덜 정확)
        self.face_tracker = cv2.TrackerCSRT_create()
        self.face_tracker.init(frame, bbox)
        self.bbox_history.append(bbox)
    
    def track_face(self, frame: np.ndarray) -> Optional[tuple]:
        """
        현재 프레임에서 얼굴 위치 추적
        
        Returns:
            bbox: (x, y, w, h) 또는 None (추적 실패 시)
        """
        if self.face_tracker is None:
            return None
        
        success, bbox = self.face_tracker.update(frame)
        
        if success:
            self.bbox_history.append(bbox)
            return bbox
        else:
            return None
    
    def smooth_bbox(self, current_bbox: tuple) -> tuple:
        """bbox 스무딩으로 떨림 방지"""
        if len(self.bbox_history) < 2:
            return current_bbox
        
        # 최근 N개 bbox의 평균 계산
        bboxes = np.array(list(self.bbox_history))
        smoothed = np.mean(bboxes, axis=0)
        
        return tuple(smoothed.astype(int))
    
    def temporal_smoothing(
        self, 
        frames: List[np.ndarray], 
        alpha: float = 0.7
    ) -> List[np.ndarray]:
        """
        시간적 스무딩 (프레임 간 부드러운 전환)
        
        Args:
            frames: 처리된 프레임 리스트
            alpha: 현재 프레임 가중치 (0.0-1.0)
        """
        if len(frames) < 2:
            return frames
        
        smoothed_frames = [frames[0]]
        
        for i in range(1, len(frames)):
            # 이전 프레임과 현재 프레임 블렌딩
            blended = cv2.addWeighted(
                frames[i], alpha,
                smoothed_frames[-1], 1 - alpha,
                0
            )
            smoothed_frames.append(blended)
        
        return smoothed_frames
    
    def should_redetect(self, frame_idx: int, interval: int = 10) -> bool:
        """일정 간격으로 재검출 필요 여부"""
        return frame_idx % interval == 0
```

---

### 3. 통합 파이프라인

```python
# agents/video_pipeline.py

from typing import Optional
from pathlib import Path
import logging
from tqdm import tqdm
from concurrent.futures import ProcessPoolExecutor, as_completed

from .video_processor import VideoProcessorAgent
from .frame_optimizer import FrameOptimizerAgent
from .faceswap import FaceSwapAgent
from .locator import FaceLocatorAgent

logger = logging.getLogger(__name__)

class VideoFaceSwapPipeline:
    """동영상 얼굴 교체 통합 파이프라인"""
    
    def __init__(self, use_tracking: bool = True, use_multiprocessing: bool = False):
        self.video_processor = VideoProcessorAgent()
        self.frame_optimizer = FrameOptimizerAgent()
        self.face_locator = FaceLocatorAgent()
        self.face_swap = FaceSwapAgent()
        
        self.use_tracking = use_tracking
        self.use_multiprocessing = use_multiprocessing
    
    def process_video(
        self,
        video_path: str,
        template_path: str,
        output_path: str,
        progress_callback: Optional[callable] = None
    ) -> dict:
        """
        동영상 얼굴 교체 메인 함수
        
        Args:
            video_path: 입력 동영상 경로
            template_path: 밈 템플릿 이미지 경로
            output_path: 결과 동영상 경로
            progress_callback: 진행률 콜백 함수
        
        Returns:
            결과 정보 딕셔너리
        """
        logger.info(f"동영상 처리 시작: {video_path}")
        
        # 1. 프레임 및 오디오 추출
        logger.info("프레임 추출 중...")
        frames, metadata = self.video_processor.extract_frames(video_path)
        total_frames = len(frames)
        
        logger.info(f"총 {total_frames}개 프레임 추출 완료")
        logger.info(f"해상도: {metadata['width']}x{metadata['height']}, FPS: {metadata['fps']}")
        
        audio_path = str(Path(output_path).with_suffix('.aac'))
        self.video_processor.extract_audio(video_path, audio_path)
        
        # 2. 템플릿 얼굴 검출 (1회만)
        logger.info("템플릿 얼굴 검출 중...")
        template_face = self.face_locator.locate_face(template_path)
        
        if template_face is None:
            raise ValueError("템플릿에서 얼굴을 찾을 수 없습니다")
        
        # 3. 각 프레임 처리
        logger.info("프레임별 얼굴 교체 시작...")
        processed_frames = []
        
        if self.use_multiprocessing:
            processed_frames = self._process_frames_parallel(
                frames, template_face, progress_callback
            )
        else:
            processed_frames = self._process_frames_sequential(
                frames, template_face, progress_callback
            )
        
        # 4. 시간적 스무딩 적용
        logger.info("시간적 스무딩 적용 중...")
        smoothed_frames = self.frame_optimizer.temporal_smoothing(processed_frames)
        
        # 5. 동영상 합성
        logger.info("동영상 합성 중...")
        self.video_processor.frames_to_video(
            smoothed_frames,
            output_path,
            fps=metadata['fps'],
            audio_path=audio_path
        )
        
        logger.info(f"처리 완료: {output_path}")
        
        return {
            'success': True,
            'output_path': output_path,
            'total_frames': total_frames,
            'duration': metadata['duration'],
            'fps': metadata['fps']
        }
    
    def _process_frames_sequential(
        self, 
        frames, 
        template_face, 
        progress_callback
    ):
        """순차 처리"""
        processed_frames = []
        user_face_cache = None
        redetect_interval = 10  # 10프레임마다 재검출
        
        for i, frame in enumerate(tqdm(frames, desc="프레임 처리")):
            # 첫 프레임 또는 재검출 시점
            if i == 0 or (self.use_tracking and self.frame_optimizer.should_redetect(i, redetect_interval)):
                # 얼굴 재검출
                user_face = self.face_locator.locate_face_from_array(frame)
                
                if user_face is None:
                    # 검출 실패 시 이전 프레임 사용
                    if processed_frames:
                        processed_frames.append(processed_frames[-1])
                    else:
                        processed_frames.append(frame)
                    continue
                
                user_face_cache = user_face
                
                # 추적기 초기화
                if self.use_tracking and hasattr(user_face, 'bbox'):
                    self.frame_optimizer.init_tracker(frame, user_face.bbox)
            
            # 얼굴 교체
            try:
                swapped = self.face_swap.swap_faces(
                    frame, 
                    template_face, 
                    user_face_cache
                )
                processed_frames.append(swapped)
            except Exception as e:
                logger.warning(f"프레임 {i} 처리 실패: {e}")
                processed_frames.append(frame)
            
            # 진행률 콜백
            if progress_callback:
                progress_callback(i + 1, len(frames))
        
        return processed_frames
    
    def _process_frames_parallel(
        self, 
        frames, 
        template_face, 
        progress_callback
    ):
        """병렬 처리 (멀티프로세싱)"""
        # 구현 복잡도가 높으므로 Phase 2에서 구현
        # 지금은 순차 처리로 fallback
        logger.warning("병렬 처리는 아직 구현되지 않았습니다. 순차 처리로 진행합니다.")
        return self._process_frames_sequential(frames, template_face, progress_callback)
```

---

## 🚀 빠른 시작 (MVP 구현)

### 최소 코드로 테스트

```python
# test_video_swap.py

import cv2
from agents.faceswap import FaceSwapAgent
from agents.locator import FaceLocatorAgent

def simple_video_swap(video_path, template_path, output_path):
    """가장 간단한 동영상 얼굴 교체"""
    
    # 1. 동영상 열기
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    # 2. 출력 동영상 준비
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    # 3. 에이전트 초기화
    locator = FaceLocatorAgent()
    swapper = FaceSwapAgent()
    
    # 4. 템플릿 얼굴 검출
    template_face = locator.locate_face(template_path)
    
    # 5. 각 프레임 처리
    frame_count = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        # 얼굴 검출 및 교체
        user_face = locator.locate_face_from_array(frame)
        
        if user_face is not None:
            swapped = swapper.swap_faces(frame, template_face, user_face)
            out.write(swapped)
        else:
            out.write(frame)  # 얼굴 없으면 원본 사용
        
        frame_count += 1
        print(f"처리 중: {frame_count} 프레임", end='\r')
    
    cap.release()
    out.release()
    
    print(f"\n완료! {output_path}")

# 테스트
if __name__ == "__main__":
    simple_video_swap(
        "input_video.mp4",
        "data/templates/distracted_boyfriend.jpg",
        "output_video.mp4"
    )
```

---

## ⚡ 성능 최적화 팁

### 1. 프레임 스킵
```python
# 30fps → 15fps로 처리 후 보간
skip_frames = 2  # 2프레임마다 1개만 처리

for i in range(0, len(frames), skip_frames):
    # 프레임 처리
    pass

# 처리 안 한 프레임은 보간으로 채움
```

### 2. 해상도 다운스케일
```python
# 처리 시 해상도를 줄이고 최종 결과만 업스케일
scale_factor = 0.5
small_frame = cv2.resize(frame, None, fx=scale_factor, fy=scale_factor)
# 처리...
result = cv2.resize(processed, (original_width, original_height))
```

### 3. GPU 최대한 활용
```python
# onnxruntime GPU 버전 사용
import onnxruntime as ort
providers = ['CUDAExecutionProvider', 'CPUExecutionProvider']
```

---

## 📊 예상 성능

| 방법 | 10초 (300프레임) | 품질 | 구현 난이도 |
|------|-----------------|------|------------|
| 기본 프레임별 | 10-15분 | ★★★★★ | ⭐ |
| 프레임 스킵 (15fps) | 5-7분 | ★★★★☆ | ⭐⭐ |
| 얼굴 추적 | 3-5분 | ★★★★☆ | ⭐⭐⭐ |
| 병렬 처리 (4코어) | 2-3분 | ★★★★★ | ⭐⭐⭐⭐ |
| GPU + 모든 최적화 | 1-2분 | ★★★★☆ | ⭐⭐⭐⭐⭐ |

---

## 🎨 UI 개선 아이디어

### Streamlit 진행률 표시
```python
import streamlit as st

progress_bar = st.progress(0)
status_text = st.empty()

def update_progress(current, total):
    progress = current / total
    progress_bar.progress(progress)
    status_text.text(f"처리 중: {current}/{total} 프레임 ({progress*100:.1f}%)")
```

---

## 🔮 고급 기능 아이디어

### 1. 선택적 프레임 처리
사용자가 시작/끝 시간 지정
```python
start_time = 2.5  # 2.5초부터
end_time = 7.0    # 7초까지만 처리
```

### 2. 여러 얼굴 지원
동영상에 여러 사람이 나오면 가장 큰 얼굴만 / 모든 얼굴 / 특정 위치 선택

### 3. 실시간 미리보기
처리 전 몇 개 프레임 샘플로 미리보기

### 4. 품질 옵션
- 고품질 (느림): 모든 프레임 처리
- 중간 품질 (보통): 프레임 스킵
- 저품질 (빠름): 해상도 다운스케일

---

## 📦 추가 패키지 설치

```bash
# requirements.txt에 추가
ffmpeg-python>=0.2.0
opencv-contrib-python>=4.8.0  # 추적기 포함 버전
moviepy>=1.0.3  # 대안 동영상 라이브러리
tqdm>=4.65.0  # 진행률 표시
```

시스템 ffmpeg 설치:
```bash
# macOS
brew install ffmpeg

# Ubuntu
sudo apt-get install ffmpeg

# Windows
# https://ffmpeg.org/download.html 에서 다운로드
```

---

## ✅ 구현 체크리스트

### Phase 1: MVP (1-2주)
- [ ] VideoProcessorAgent 구현
- [ ] 프레임 추출 기능
- [ ] 프레임별 얼굴 교체
- [ ] 동영상 재합성
- [ ] 오디오 합성
- [ ] 기본 테스트

### Phase 2: 최적화 (1주)
- [ ] FrameOptimizerAgent 구현
- [ ] 얼굴 추적 기능
- [ ] 배치 처리
- [ ] 프레임 스킵 옵션
- [ ] 성능 벤치마크

### Phase 3: 품질 (3-5일)
- [ ] 시간적 스무딩
- [ ] bbox 스무딩
- [ ] 경계 블렌딩 개선
- [ ] 품질 테스트

### Phase 4: UI (2-3일)
- [ ] Streamlit에 동영상 업로드
- [ ] 진행률 표시
- [ ] 결과 동영상 재생
- [ ] 옵션 설정 UI

---

## 🚨 주의사항

1. **동영상 길이 제한**
   - 10초 이하로 제한 (프론트엔드에서 검증)
   - 파일 크기 제한 (예: 100MB)

2. **메모리 관리**
   - 전체 프레임을 메모리에 올리면 OOM 가능
   - 스트리밍 방식으로 처리 (프레임 읽기 → 처리 → 쓰기)

3. **오디오 동기화**
   - 프레임 처리 후 fps가 변하지 않도록 주의
   - ffmpeg로 정확한 오디오 싱크

4. **윤리적 고려**
   - 동영상 얼굴 교체는 더 큰 윤리적 문제
   - 딥페이크 악용 방지 경고 추가

---

## 🎯 다음 단계

1. **Phase 1 MVP부터 시작** (가장 추천)
   - 단순하지만 작동하는 버전
   - 빠른 검증

2. **필요한 파일 생성**
   ```
   agents/video_processor.py
   agents/frame_optimizer.py
   agents/video_pipeline.py
   tests/test_video_swap.py
   ```

3. **API 엔드포인트 추가**
   ```
   POST /swap_video
   - video_file: 동영상 파일
   - template_id: 템플릿 ID
   - options: 처리 옵션 (quality, fps 등)
   ```

4. **Streamlit UI 확장**
   - 탭 추가: "이미지 교체" / "동영상 교체"
   - 동영상 업로드 위젯
   - 처리 옵션 선택

---

이 계획서를 바탕으로 단계적으로 구현하시면 됩니다! 어떤 Phase부터 시작하시겠어요? 코드 구현을 도와드릴까요?

