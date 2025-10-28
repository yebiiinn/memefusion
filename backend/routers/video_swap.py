"""
Video Face Swap Router
동영상 얼굴 교체 API를 제공합니다.
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pathlib import Path
from uuid import uuid4
from pydantic import BaseModel
from typing import Optional
import traceback
import logging
import subprocess

from agents.video_pipeline import VideoFaceSwapPipeline

logger = logging.getLogger(__name__)
router = APIRouter()

# 출력 디렉토리
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class VideoSwapResponse(BaseModel):
    """동영상 얼굴 교체 응답 모델"""
    success: bool
    result_path: str
    template_id: str
    message: str
    total_frames: int
    processed_frames: int
    duration: float
    fps: float
    resolution: str
    has_audio: bool


@router.post("/", response_model=VideoSwapResponse)
async def swap_video_face(
    user_image: UploadFile = File(..., description="사용자 얼굴 이미지"),
    video_template_id: str = Form("auto", description="동영상 템플릿 ID (auto면 자동 선택)"),
    user_hint: str = Form("funny", description="밈 분위기 힌트 (funny, serious, ending 등)"),
    video_template: Optional[UploadFile] = File(None, description="업로드된 동영상 템플릿 (선택)")
):
    """
    밈 동영상 템플릿의 얼굴을 사용자 얼굴로 교체합니다.
    
    Args:
        user_image: 사용자 얼굴 이미지 파일
        video_template_id: 동영상 템플릿 ID (선택)
        video_template: 업로드된 동영상 템플릿 (선택, 10초 이하)
        
    Returns:
        VideoSwapResponse: 처리 결과 정보
    """
    # 고유 ID 생성
    uid = uuid4().hex
    
    try:
        # 1. 사용자 이미지 저장
        image_ext = Path(user_image.filename).suffix or '.jpg'
        user_image_path = OUTPUT_DIR / f"{uid}_user{image_ext}"
        
        logger.info(f"\n📥 사용자 이미지 업로드 중: {user_image.filename}")
        
        with open(user_image_path, "wb") as f:
            content = await user_image.read()
            f.write(content)
        
        logger.info(f"💾 저장 완료: {user_image_path} ({len(content) / 1024 / 1024:.2f} MB)")
        
        # 2. 동영상 템플릿 처리
        video_template_path = None
        
        if video_template is not None or video_template_id == "uploaded":
            # 업로드된 동영상 템플릿 사용
            if video_template is not None:
                orig_ext = (Path(video_template.filename).suffix or '.mp4').lower()
                temp_upload_path = OUTPUT_DIR / f"{uid}_template{orig_ext}"
                
                with open(temp_upload_path, "wb") as f:
                    video_content = await video_template.read()
                    f.write(video_content)
                
                logger.info(f"📥 동영상 템플릿 업로드: {video_template.filename}")
                used_template_id = "uploaded"

                # GIF 업로드 시 MP4로 변환
                if orig_ext == '.gif':
                    try:
                        converted_path = OUTPUT_DIR / f"{uid}_template_converted.mp4"
                        cmd = [
                            'ffmpeg',
                            '-y',
                            '-i', str(temp_upload_path),
                            '-movflags', '+faststart',
                            '-pix_fmt', 'yuv420p',
                            '-vf', 'fps=24',
                            '-c:v', 'libx264',
                            str(converted_path)
                        ]
                        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
                        video_template_path = converted_path
                        logger.info(f"GIF를 MP4로 변환 완료: {video_template_path}")
                    except Exception as e:
                        logger.error(f"GIF 변환 실패: {e}")
                        raise HTTPException(status_code=400, detail=f"GIF 변환 실패: {e}")
                else:
                    video_template_path = temp_upload_path
            else:
                raise HTTPException(status_code=400, detail="Upload 모드인데 동영상 템플릿 파일이 없습니다")
        else:
            # 기본 동영상 템플릿 사용 (data/templates에서)
            if video_template_id == "auto":
                # Auto 모드: user_hint를 사용해서 동영상 템플릿 선택
                # 참고: 현재는 이미지 템플릿만 있으므로 동영상 템플릿은 아직 없음
                # 임시로 이미지 템플릿 경로를 사용하되, 추후 동영상 템플릿 폴더 추가 필요
                from agents.selector import select_template
                
                # 힌트 기반 선택
                selected = select_template(user_hint)
                if selected:
                    # 이미지 템플릿이므로 동영상이 필요하다고 에러 발생
                    raise HTTPException(
                        status_code=400, 
                        detail="Auto 모드는 동영상 템플릿이 필요합니다. data/templates/에 동영상 템플릿을 추가하거나 Upload 모드를 사용하세요."
                    )
                else:
                    raise HTTPException(status_code=400, detail="사용 가능한 동영상 템플릿이 없습니다")
                
            else:
                # Manual 모드: video_template_id로 직접 선택
                # 참고: 현재는 이미지 템플릿만 있으므로 동영상 템플릿 ID로 찾을 수 없음
                # 추후 동영상 템플릿 폴더 및 매핑 추가 필요
                raise HTTPException(
                    status_code=400, 
                    detail="Manual 모드는 동영상 템플릿이 필요합니다. data/templates/에 동영상 템플릿을 추가하거나 Upload 모드를 사용하세요."
                )
        
        # 3. 동영상 얼굴 교체 수행
        result_path = OUTPUT_DIR / f"{uid}_result.mp4"
        
        logger.info("🎬 동영상 얼굴 교체 시작...")
        logger.info(f"  사용자 이미지: {user_image_path}")
        logger.info(f"  동영상 템플릿: {video_template_path}")
        
        pipeline = VideoFaceSwapPipeline()
        result = pipeline.process_video(
            user_image_path=str(user_image_path),
            template_video_path=str(video_template_path),
            output_path=str(result_path)
        )
        
        logger.info(f"✅ 처리 완료: {result_path}")
        
        # 4. 응답 생성
        return VideoSwapResponse(
            success=True,
            result_path=str(result_path.absolute()),
            template_id=used_template_id,
            message="동영상 얼굴 교체 완료!",
            total_frames=result['total_frames'],
            processed_frames=result['processed_frames'],
            duration=result['duration'],
            fps=result['fps'],
            resolution=result['resolution'],
            has_audio=result['has_audio']
        )
        
    except ValueError as e:
        # 유효성 검사 실패 (동영상 길이 등)
        logger.error(f"❌ 유효성 검사 실패: {e}")
        raise HTTPException(status_code=400, detail=str(e))
        
    except Exception as e:
        # 기타 에러
        logger.error(f"❌ 동영상 처리 실패: {e}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500, 
            detail=f"동영상 처리 중 오류 발생: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """서비스 상태 확인"""
    return {
        "status": "ok",
        "service": "video_face_swap",
        "version": "1.0.0"
    }

