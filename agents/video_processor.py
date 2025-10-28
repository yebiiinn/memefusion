"""
VideoProcessor Agent
동영상 전처리 및 후처리를 담당하는 에이전트
"""

import cv2
import subprocess
import logging
from pathlib import Path
from typing import List, Tuple, Dict, Optional
import numpy as np

logger = logging.getLogger(__name__)


class VideoProcessorAgent:
    """동영상 전처리 및 후처리 에이전트"""
    
    def __init__(self):
        self.name = "VideoProcessor"
        logger.info(f"{self.name} Agent 초기화")
    
    def extract_frames(self, video_path: str) -> Tuple[List[np.ndarray], Dict]:
        """
        동영상에서 프레임 추출
        
        Args:
            video_path: 동영상 파일 경로
        
        Returns:
            frames: 프레임 리스트 (numpy array)
            metadata: 동영상 메타데이터 (fps, 해상도, 총 프레임 수 등)
        """
        logger.info(f"프레임 추출 시작: {video_path}")
        
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"동영상을 열 수 없습니다: {video_path}")
        
        # 메타데이터 추출
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        metadata = {
            'fps': fps,
            'width': width,
            'height': height,
            'total_frames': total_frames,
            'duration': total_frames / fps if fps > 0 else 0
        }
        
        logger.info(f"동영상 정보: {width}x{height}, {fps}fps, {total_frames}프레임, {metadata['duration']:.2f}초")
        
        # 프레임 추출
        frames = []
        frame_count = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            frames.append(frame)
            frame_count += 1
        
        cap.release()
        
        logger.info(f"프레임 추출 완료: {frame_count}개")
        
        return frames, metadata
    
    def extract_audio(self, video_path: str, output_path: str) -> bool:
        """
        동영상에서 오디오 추출 (ffmpeg 사용)
        
        Args:
            video_path: 입력 동영상 경로
            output_path: 출력 오디오 경로 (예: audio.aac)
        
        Returns:
            성공 여부
        """
        logger.info(f"오디오 추출 시작: {video_path} -> {output_path}")
        
        try:
            # ffmpeg 명령어로 오디오 추출
            cmd = [
                'ffmpeg',
                '-i', video_path,
                '-vn',  # 비디오 제외
                '-acodec', 'aac',
                '-b:a', '128k',
                '-y',  # 덮어쓰기
                output_path
            ]
            
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )
            
            logger.info(f"오디오 추출 성공: {output_path}")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.warning(f"오디오 추출 실패 (동영상에 오디오가 없을 수 있음): {e}")
            return False
        except FileNotFoundError:
            logger.error("ffmpeg를 찾을 수 없습니다. ffmpeg를 설치해주세요.")
            return False
    
    def frames_to_video(
        self, 
        frames: List[np.ndarray], 
        output_path: str, 
        fps: float = 30.0,
        audio_path: Optional[str] = None
    ) -> bool:
        """
        프레임을 동영상으로 합성
        
        Args:
            frames: 프레임 리스트
            output_path: 출력 동영상 경로
            fps: 프레임레이트
            audio_path: 오디오 파일 경로 (선택)
        
        Returns:
            성공 여부
        """
        if not frames:
            raise ValueError("프레임이 비어있습니다")
        
        logger.info(f"동영상 합성 시작: {len(frames)}개 프레임 -> {output_path}")
        
        height, width = frames[0].shape[:2]
        
        # 임시 동영상 생성 (오디오 없음)
        temp_video = str(Path(output_path).parent / f"temp_{Path(output_path).name}")
        
        # VideoWriter 설정
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(temp_video, fourcc, fps, (width, height))
        
        if not out.isOpened():
            raise ValueError("VideoWriter를 열 수 없습니다")
        
        # 프레임 쓰기
        for i, frame in enumerate(frames):
            out.write(frame)
            if (i + 1) % 30 == 0:
                logger.debug(f"프레임 쓰기 진행: {i + 1}/{len(frames)}")
        
        out.release()
        logger.info(f"임시 동영상 생성 완료: {temp_video}")
        
        # 항상 ffmpeg로 웹 호환 형식으로 재인코딩 (H.264)
        if audio_path and Path(audio_path).exists():
            logger.info(f"오디오 합성 및 H.264 인코딩 중: {audio_path}")
            success = self._merge_audio(temp_video, audio_path, output_path)
        else:
            logger.info(f"H.264 인코딩 중 (오디오 없음)")
            success = self._reencode_to_h264(temp_video, output_path)
        
        # 임시 파일 삭제
        try:
            Path(temp_video).unlink()
        except Exception as e:
            logger.warning(f"임시 파일 삭제 실패: {e}")
        
        if success:
            logger.info(f"동영상 합성 완료: {output_path}")
            return True
        else:
            logger.error("동영상 인코딩 실패")
            return False
    
    def _reencode_to_h264(self, video_path: str, output_path: str) -> bool:
        """
        동영상을 H.264 코덱으로 재인코딩 (웹 브라우저 호환)
        
        Args:
            video_path: 입력 동영상 경로
            output_path: 출력 동영상 경로
        
        Returns:
            성공 여부
        """
        try:
            cmd = [
                'ffmpeg',
                '-i', video_path,
                '-c:v', 'libx264',  # H.264 코덱 (웹 브라우저 호환)
                '-preset', 'medium',  # 인코딩 속도/품질 균형
                '-crf', '23',  # 화질 (낮을수록 좋음, 18-28 권장)
                '-pix_fmt', 'yuv420p',  # 브라우저 호환을 위한 픽셀 포맷
                '-movflags', '+faststart',  # 웹 스트리밍 최적화
                '-y',  # 덮어쓰기
                output_path
            ]
            
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )
            
            logger.info("H.264 인코딩 성공")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"H.264 인코딩 실패: {e.stderr.decode()}")
            return False
        except FileNotFoundError:
            logger.error("ffmpeg를 찾을 수 없습니다.")
            return False
    
    def _merge_audio(self, video_path: str, audio_path: str, output_path: str) -> bool:
        """
        동영상과 오디오 합성 (ffmpeg 사용)
        
        Args:
            video_path: 입력 동영상 경로
            audio_path: 입력 오디오 경로
            output_path: 출력 동영상 경로
        
        Returns:
            성공 여부
        """
        try:
            cmd = [
                'ffmpeg',
                '-i', video_path,
                '-i', audio_path,
                '-c:v', 'libx264',  # H.264 코덱 (웹 브라우저 호환)
                '-c:a', 'aac',
                '-preset', 'medium',
                '-crf', '23',
                '-pix_fmt', 'yuv420p',  # 브라우저 호환을 위한 픽셀 포맷
                '-movflags', '+faststart',  # 웹 스트리밍 최적화
                '-shortest',  # 짧은 쪽에 맞춤
                '-y',  # 덮어쓰기
                output_path
            ]
            
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )
            
            logger.info("오디오 합성 및 H.264 인코딩 성공")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"오디오 합성 실패: {e.stderr.decode()}")
            return False
        except FileNotFoundError:
            logger.error("ffmpeg를 찾을 수 없습니다.")
            return False
    
    def get_video_info(self, video_path: str) -> Dict:
        """
        동영상 정보 조회
        
        Args:
            video_path: 동영상 파일 경로
        
        Returns:
            동영상 메타데이터
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"동영상을 열 수 없습니다: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        cap.release()
        
        return {
            'fps': fps,
            'width': width,
            'height': height,
            'total_frames': total_frames,
            'duration': total_frames / fps if fps > 0 else 0
        }
    
    def validate_video(self, video_path: str, max_duration: float = 10.0) -> Tuple[bool, str]:
        """
        동영상 유효성 검사
        
        Args:
            video_path: 동영상 파일 경로
            max_duration: 최대 허용 길이 (초)
        
        Returns:
            (유효 여부, 메시지)
        """
        try:
            info = self.get_video_info(video_path)
            
            if info['duration'] > max_duration:
                return False, f"동영상이 너무 깁니다 (최대 {max_duration}초, 현재 {info['duration']:.2f}초)"
            
            if info['duration'] <= 0:
                return False, "동영상 길이를 확인할 수 없습니다"
            
            if info['total_frames'] == 0:
                return False, "프레임이 없는 동영상입니다"
            
            return True, "유효한 동영상입니다"
            
        except Exception as e:
            return False, f"동영상 검증 실패: {str(e)}"

