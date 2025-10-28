"""
Video Face Swap Pipeline
동영상 얼굴 교체 통합 파이프라인
"""

import logging
from typing import Optional, Callable, Dict
from pathlib import Path
import numpy as np
from tqdm import tqdm
import cv2

from .video_processor import VideoProcessorAgent
from .locator import locate_main_face
from tools.insight_loader import load_insight

logger = logging.getLogger(__name__)


class VideoFaceSwapPipeline:
    """동영상 얼굴 교체 통합 파이프라인"""
    
    def __init__(self):
        self.video_processor = VideoProcessorAgent()
        self.app = None
        self.swapper = None
        logger.info("VideoFaceSwapPipeline 초기화")
    
    def _ensure_models_loaded(self):
        """InsightFace 모델 로드 (lazy loading)"""
        if self.app is None or self.swapper is None:
            logger.info("InsightFace 모델 로딩 중...")
            self.app, self.swapper = load_insight()
            logger.info("InsightFace 모델 로드 완료")
    
    def process_video(
        self,
        user_image_path: str,
        template_video_path: str,
        output_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> Dict:
        """
        동영상 얼굴 교체 메인 함수
        
        Args:
            user_image_path: 사용자 얼굴 이미지 경로
            template_video_path: 밈 템플릿 동영상 경로
            output_path: 결과 동영상 경로
            progress_callback: 진행률 콜백 함수 (current, total)
        
        Returns:
            결과 정보 딕셔너리
        """
        logger.info("=" * 60)
        logger.info("동영상 얼굴 교체 시작")
        logger.info(f"사용자 이미지: {user_image_path}")
        logger.info(f"템플릿 동영상: {template_video_path}")
        logger.info(f"출력: {output_path}")
        logger.info("=" * 60)
        
        # 모델 로드
        self._ensure_models_loaded()
        
        # 1. 동영상 유효성 검사
        valid, msg = self.video_processor.validate_video(template_video_path, max_duration=10.0)
        if not valid:
            raise ValueError(msg)
        
        logger.info(f"✓ 동영상 유효성 검사 통과: {msg}")
        
        # 2. 프레임 추출 (템플릿 동영상에서)
        logger.info("\n[1/5] 프레임 추출 중...")
        frames, metadata = self.video_processor.extract_frames(template_video_path)
        total_frames = len(frames)
        
        logger.info(f"✓ {total_frames}개 프레임 추출 완료")
        logger.info(f"  - 해상도: {metadata['width']}x{metadata['height']}")
        logger.info(f"  - FPS: {metadata['fps']}")
        logger.info(f"  - 길이: {metadata['duration']:.2f}초")
        
        # 3. 오디오 추출 (템플릿 동영상에서)
        logger.info("\n[2/5] 오디오 추출 중...")
        audio_path = str(Path(output_path).parent / f"{Path(output_path).stem}_audio.aac")
        has_audio = self.video_processor.extract_audio(template_video_path, audio_path)
        
        if has_audio:
            logger.info(f"✓ 오디오 추출 완료: {audio_path}")
        else:
            logger.info("ℹ 오디오 없음 또는 추출 실패 (비디오만 처리)")
            audio_path = None
        
        # 4. 사용자 얼굴 검출 (1회만)
        logger.info("\n[3/5] 사용자 얼굴 검출 중...")
        user_img, user_face = locate_main_face(user_image_path)
        logger.info(f"✓ 사용자 얼굴 검출 완료")
        
        # 5. 각 프레임 처리
        logger.info(f"\n[4/5] 프레임별 얼굴 교체 중... (총 {total_frames}개)")
        processed_frames = self._process_frames(
            frames, 
            user_img,
            user_face,
            progress_callback
        )
        
        logger.info(f"✓ {len(processed_frames)}개 프레임 처리 완료")
        
        # 6. 동영상 합성
        logger.info("\n[5/5] 동영상 합성 중...")
        success = self.video_processor.frames_to_video(
            processed_frames,
            output_path,
            fps=metadata['fps'],
            audio_path=audio_path
        )
        
        if not success:
            raise RuntimeError("동영상 합성 실패")
        
        # 임시 오디오 파일 삭제
        if audio_path and Path(audio_path).exists():
            try:
                Path(audio_path).unlink()
                logger.debug(f"임시 오디오 파일 삭제: {audio_path}")
            except Exception as e:
                logger.warning(f"임시 파일 삭제 실패: {e}")
        
        logger.info("=" * 60)
        logger.info(f"✅ 동영상 얼굴 교체 완료!")
        logger.info(f"✅ 결과 파일: {output_path}")
        logger.info("=" * 60)
        
        return {
            'success': True,
            'output_path': output_path,
            'total_frames': total_frames,
            'processed_frames': len(processed_frames),
            'duration': metadata['duration'],
            'fps': metadata['fps'],
            'resolution': f"{metadata['width']}x{metadata['height']}",
            'has_audio': has_audio
        }
    
    def _process_frames(
        self, 
        frames,
        user_img,
        user_face,
        progress_callback: Optional[Callable] = None
    ):
        """
        프레임별로 얼굴 교체 수행
        
        Args:
            frames: 프레임 리스트 (템플릿 동영상의 프레임들)
            user_img: 사용자 이미지 배열
            user_face: 사용자 얼굴 객체
            progress_callback: 진행률 콜백
        
        Returns:
            처리된 프레임 리스트
        """
        processed_frames = []
        template_face_cache = None  # 이전 프레임의 얼굴 캐싱
        failed_count = 0
        
        # tqdm 진행률 표시
        for i, frame in enumerate(tqdm(frames, desc="프레임 처리", unit="frame")):
            try:
                # 프레임에서 템플릿 얼굴 검출 (동영상의 각 프레임에서)
                template_faces = self.app.get(frame)
                
                if template_faces and len(template_faces) > 0:
                    # 가장 큰 얼굴 선택
                    template_faces.sort(
                        key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]), 
                        reverse=True
                    )
                    template_face = template_faces[0]
                    template_face_cache = template_face  # 캐싱
                elif template_face_cache is not None:
                    # 얼굴 검출 실패 시 이전 얼굴 사용
                    template_face = template_face_cache
                else:
                    # 얼굴이 없고 캐시도 없으면 원본 사용
                    logger.debug(f"프레임 {i}: 얼굴 없음, 원본 사용")
                    processed_frames.append(frame)
                    failed_count += 1
                    continue
                
                # 얼굴 교체 수행 (템플릿 동영상의 프레임에 사용자 얼굴을 붙임)
                result = self.swapper.get(
                    frame,  # 템플릿 동영상 프레임
                    template_face,  # 템플릿 동영상의 얼굴
                    user_face,  # 사용자 얼굴
                    paste_back=True
                )
                
                processed_frames.append(result)
                
            except Exception as e:
                logger.warning(f"프레임 {i} 처리 실패: {e}")
                # 실패 시 원본 프레임 사용
                processed_frames.append(frame)
                failed_count += 1
            
            # 진행률 콜백 호출
            if progress_callback:
                progress_callback(i + 1, len(frames))
        
        if failed_count > 0:
            logger.warning(f"⚠ {failed_count}개 프레임 처리 실패 (원본 사용)")
        
        return processed_frames
    
    def process_video_simple(
        self,
        user_image_path: str,
        template_video_path: str,
        output_path: str
    ) -> str:
        """
        간단한 인터페이스 (콜백 없음)
        
        Args:
            user_image_path: 사용자 얼굴 이미지
            template_video_path: 템플릿 동영상
            output_path: 출력 동영상
        
        Returns:
            출력 파일 경로
        """
        result = self.process_video(
            user_image_path,
            template_video_path,
            output_path
        )
        
        if result['success']:
            return result['output_path']
        else:
            raise RuntimeError("동영상 처리 실패")


def simple_video_swap(user_image_path: str, template_video_path: str, output_path: str):
    """
    가장 간단한 동영상 얼굴 교체 함수
    
    Args:
        user_image_path: 사용자 얼굴 이미지 경로
        template_video_path: 템플릿 동영상 경로
        output_path: 출력 동영상 경로
    
    Example:
        >>> simple_video_swap("my_face.jpg", "meme_video.mp4", "output.mp4")
    """
    pipeline = VideoFaceSwapPipeline()
    return pipeline.process_video_simple(user_image_path, template_video_path, output_path)

