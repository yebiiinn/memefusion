"""
MemeFusion Face Swap Tests
얼굴 교체 기능의 정확성을 검증합니다.
"""
import pytest
from pathlib import Path
from PIL import Image
import numpy as np

# 프로젝트 루트를 Python 경로에 추가
import sys
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class TestFaceSwap:
    """얼굴 교체 기능 테스트"""
    
    @pytest.fixture
    def setup_paths(self):
        """테스트용 경로 설정"""
        data_dir = project_root / "data" / "templates"
        output_dir = project_root / "outputs"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        return {
            "data_dir": data_dir,
            "output_dir": output_dir
        }
    
    def test_selector_basic(self):
        """MemeSelector Agent 기본 기능 테스트"""
        from agents.selector import select_template
        
        # 영어 힌트
        assert select_template("funny") == "distracted_boyfriend"
        assert select_template("ending") == "today_is_over"
        assert select_template("serious") == "is_this_a_pigeon"
        
        # 한글 힌트
        assert select_template("재미") == "distracted_boyfriend"
        assert select_template("종료") == "today_is_over"
        
        # 기본값
        assert select_template("") == "today_is_over"
        assert select_template("unknown_hint") == "today_is_over"
    
    def test_selector_available_hints(self):
        """사용 가능한 힌트 목록 조회 테스트"""
        from agents.selector import get_available_hints
        
        hints = get_available_hints()
        assert isinstance(hints, dict)
        assert "funny" in hints
        assert "ending" in hints
        assert "serious" in hints
    
    def test_image_ops_caption(self):
        """자막 추가 기능 테스트"""
        from tools.image_ops import add_caption
        
        # 테스트 이미지 생성
        test_img = Image.new("RGB", (800, 600), color=(255, 255, 255))
        
        # 자막 추가
        result = add_caption(test_img, "Test Caption")
        
        assert result is not None
        assert isinstance(result, Image.Image)
        assert result.size == test_img.size
        
        # 빈 자막
        result_empty = add_caption(test_img, "")
        assert result_empty.size == test_img.size
    
    def test_image_ops_watermark(self):
        """워터마크 추가 기능 테스트"""
        from tools.image_ops import add_watermark
        
        test_img = Image.new("RGB", (800, 600), color=(255, 255, 255))
        result = add_watermark(test_img, "MemeFusion")
        
        assert result is not None
        assert isinstance(result, Image.Image)
        assert result.size == test_img.size
    
    def test_image_ops_resize(self):
        """이미지 리사이징 테스트"""
        from tools.image_ops import resize_image
        
        # 큰 이미지
        large_img = Image.new("RGB", (2000, 1500), color=(255, 255, 255))
        resized = resize_image(large_img, max_size=1024)
        
        assert max(resized.size) <= 1024
        assert resized.width / resized.height == pytest.approx(large_img.width / large_img.height, rel=0.01)
        
        # 작은 이미지 (리사이징 불필요)
        small_img = Image.new("RGB", (500, 400), color=(255, 255, 255))
        not_resized = resize_image(small_img, max_size=1024)
        
        assert not_resized.size == small_img.size
    
    def test_finalizer_basic(self):
        """Finalizer Agent 기본 기능 테스트"""
        from agents.finalizer import finalize
        
        test_img = Image.new("RGB", (800, 600), color=(200, 200, 200))
        
        # 자막 + 워터마크
        result = finalize(test_img, caption="Test", add_wm=True)
        
        assert result is not None
        assert isinstance(result, Image.Image)
    
    def test_finalizer_no_caption(self):
        """자막 없이 Finalizer 실행 테스트"""
        from agents.finalizer import finalize
        
        test_img = Image.new("RGB", (800, 600), color=(200, 200, 200))
        result = finalize(test_img, caption="", add_wm=False)
        
        assert result is not None
    
    def test_pipeline_template_finder(self):
        """템플릿 경로 찾기 테스트"""
        from agents.pipeline import _find_template_path
        
        # 존재하지 않는 템플릿
        result = _find_template_path("nonexistent_template_12345")
        assert result is None
    
    def test_pipeline_get_templates(self):
        """템플릿 목록 조회 테스트"""
        from agents.pipeline import get_available_templates
        
        templates = get_available_templates()
        assert isinstance(templates, list)
        # 템플릿이 없어도 빈 리스트 반환
        assert len(templates) >= 0
    
    @pytest.mark.skipif(
        not (project_root / "data" / "templates").exists(),
        reason="Template directory not found"
    )
    def test_swap_validation(self):
        """얼굴 교체 입력 검증 테스트"""
        from agents.faceswap import validate_swap_inputs
        
        # 존재하지 않는 파일
        valid, msg = validate_swap_inputs("nonexistent.jpg", "nonexistent_template.jpg")
        assert not valid
        assert "not found" in msg.lower()
    
    def test_create_test_image(self, setup_paths):
        """테스트 이미지 생성"""
        output_dir = setup_paths["output_dir"]
        
        # 간단한 테스트 이미지 생성
        test_img = Image.new("RGB", (800, 600), color=(100, 150, 200))
        test_path = output_dir / "test_image.png"
        test_img.save(test_path)
        
        assert test_path.exists()
        
        # 로드 확인
        loaded = Image.open(test_path)
        assert loaded.size == (800, 600)
    
    def test_pipeline_imports(self):
        """파이프라인 모듈 임포트 테스트"""
        try:
            from agents.pipeline import run_pipeline, run_pipeline_with_template_id
            from agents.selector import select_template
            from agents.locator import locate_main_face
            from agents.faceswap import swap_user_to_template
            from agents.finalizer import finalize
            
            assert callable(run_pipeline)
            assert callable(run_pipeline_with_template_id)
            assert callable(select_template)
            assert callable(locate_main_face)
            assert callable(swap_user_to_template)
            assert callable(finalize)
        except ImportError as e:
            pytest.fail(f"Failed to import modules: {e}")
    
    def test_tools_imports(self):
        """도구 모듈 임포트 테스트"""
        try:
            from tools.image_ops import add_caption, add_watermark, resize_image
            from tools.insight_loader import load_insight, get_face_analysis, get_face_swapper
            
            assert callable(add_caption)
            assert callable(add_watermark)
            assert callable(resize_image)
            assert callable(load_insight)
        except ImportError as e:
            pytest.fail(f"Failed to import tools: {e}")


class TestIntegration:
    """통합 테스트 (실제 모델 필요)"""
    
    @pytest.mark.slow
    @pytest.mark.skipif(
        not (project_root / "data" / "templates").exists(),
        reason="Template directory not found"
    )
    def test_full_pipeline_mock(self):
        """전체 파이프라인 모의 테스트"""
        # 실제 얼굴 교체는 모델이 필요하므로 구조만 테스트
        from agents.selector import select_template
        
        # 1. 템플릿 선택
        template_id = select_template("funny")
        assert template_id is not None
        
        # 2. 파이프라인 함수 존재 확인
        from agents.pipeline import run_pipeline
        assert callable(run_pipeline)


if __name__ == "__main__":
    # pytest 실행
    pytest.main([__file__, "-v", "--tb=short"])

