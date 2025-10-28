"""
동영상 얼굴 교체 테스트 스크립트

간단한 동영상 얼굴 교체를 테스트합니다.
"""

import sys
from pathlib import Path
import argparse
import logging

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents.video_pipeline import VideoFaceSwapPipeline

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def test_video_swap(
    video_path: str,
    template_path: str,
    output_path: str = None
):
    """
    동영상 얼굴 교체 테스트
    
    Args:
        video_path: 입력 동영상 경로
        template_path: 템플릿 이미지 경로
        output_path: 출력 동영상 경로 (None이면 자동 생성)
    """
    # 경로 검증
    video_path = Path(video_path)
    template_path = Path(template_path)
    
    if not video_path.exists():
        logger.error(f"동영상 파일을 찾을 수 없습니다: {video_path}")
        return False
    
    if not template_path.exists():
        logger.error(f"템플릿 파일을 찾을 수 없습니다: {template_path}")
        return False
    
    # 출력 경로 설정
    if output_path is None:
        output_dir = Path("outputs")
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / f"test_result_{video_path.stem}.mp4"
    else:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
    
    logger.info("=" * 60)
    logger.info("동영상 얼굴 교체 테스트 시작")
    logger.info("=" * 60)
    logger.info(f"입력 동영상: {video_path}")
    logger.info(f"템플릿: {template_path}")
    logger.info(f"출력: {output_path}")
    logger.info("=" * 60)
    
    try:
        # 파이프라인 생성 및 실행
        pipeline = VideoFaceSwapPipeline()
        
        result = pipeline.process_video(
            video_path=str(video_path),
            template_path=str(template_path),
            output_path=str(output_path)
        )
        
        if result['success']:
            logger.info("\n" + "=" * 60)
            logger.info("✅ 테스트 성공!")
            logger.info("=" * 60)
            logger.info(f"결과 파일: {result['output_path']}")
            logger.info(f"총 프레임: {result['total_frames']}")
            logger.info(f"처리된 프레임: {result['processed_frames']}")
            logger.info(f"길이: {result['duration']:.2f}초")
            logger.info(f"FPS: {result['fps']}")
            logger.info(f"해상도: {result['resolution']}")
            logger.info(f"오디오: {'있음' if result['has_audio'] else '없음'}")
            logger.info("=" * 60)
            return True
        else:
            logger.error("❌ 처리 실패")
            return False
            
    except Exception as e:
        logger.error(f"❌ 오류 발생: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description="동영상 얼굴 교체 테스트",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
예시:
  # 기본 사용법
  python test_video_swap.py input.mp4 data/templates/template1.jpg
  
  # 출력 경로 지정
  python test_video_swap.py input.mp4 template.jpg -o result.mp4
  
  # 샘플 테스트 (템플릿만 있으면 됨)
  python test_video_swap.py --sample data/templates/template1.jpg
        """
    )
    
    parser.add_argument(
        'video',
        nargs='?',
        help='입력 동영상 파일 경로'
    )
    
    parser.add_argument(
        'template',
        nargs='?',
        help='템플릿 이미지 파일 경로'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='출력 동영상 파일 경로 (기본값: outputs/test_result_*.mp4)'
    )
    
    parser.add_argument(
        '--sample',
        action='store_true',
        help='샘플 동영상 생성 후 테스트 (비디오 없을 때)'
    )
    
    args = parser.parse_args()
    
    # 샘플 모드
    if args.sample:
        logger.info("샘플 모드는 아직 구현되지 않았습니다.")
        logger.info("실제 동영상 파일을 사용해주세요.")
        return
    
    # 인자 검증
    if not args.video or not args.template:
        parser.print_help()
        return
    
    # 테스트 실행
    success = test_video_swap(
        args.video,
        args.template,
        args.output
    )
    
    if success:
        logger.info("\n✨ 모든 테스트가 완료되었습니다!")
    else:
        logger.error("\n❌ 테스트 실패")
        sys.exit(1)


if __name__ == "__main__":
    main()

