"""
Agent Pipeline Orchestration
4개 에이전트(Selector, Locator, Swap, Finalizer)를 연결하여 전체 파이프라인을 실행합니다.
"""
from pathlib import Path
from PIL import Image
from typing import Tuple, Optional

from .selector import select_template
from .locator import locate_main_face
from .faceswap import swap_user_to_template, validate_swap_inputs
from .finalizer import finalize

# 템플릿 디렉토리
TEMPLATE_DIR = Path(__file__).parent.parent / "data" / "templates"


def run_pipeline(
    user_path: str,
    user_hint: str = "funny",
    caption: str = "",
    add_watermark: bool = True,
    max_size: int = 1024
) -> Tuple[Image.Image, str]:
    """
    전체 MemeFusion 파이프라인을 실행합니다.
    
    파이프라인 흐름:
    1. MemeSelector: 사용자 힌트 → 템플릿 ID 선택
    2. FaceLocator: 템플릿에서 대상 얼굴 검출
    3. FaceSwap: 사용자 얼굴을 템플릿 얼굴과 교체
    4. Finalizer: 자막, 워터마크 추가하여 최종 완성
    
    Args:
        user_path: 사용자 얼굴 이미지 경로
        user_hint: 밈 분위기 힌트 (예: "funny", "serious", "ending")
        caption: 추가할 자막 (선택)
        add_watermark: 워터마크 추가 여부
        max_size: 최대 이미지 크기
        
    Returns:
        Tuple[Image.Image, str]: (최종 이미지, 선택된 템플릿 ID)
        
    Raises:
        ValueError: 얼굴을 찾을 수 없거나 파일이 없는 경우
    """
    print("\n" + "="*60)
    print("🎭 MemeFusion Pipeline Starting...")
    print("="*60)
    
    # 1. MemeSelector Agent: 템플릿 선택
    print(f"\n[1/4] MemeSelector Agent")
    print(f"  User hint: '{user_hint}'")
    template_id = select_template(user_hint)
    print(f"✓ Selected template: {template_id}")
    
    # 템플릿 파일 찾기 (없으면 폴백 템플릿 사용)
    template_path = _find_template_path(template_id)
    if template_path is None:
        fallback = _find_any_template_path()
        if fallback is None:
            raise ValueError(f"Template not found and no templates available in {TEMPLATE_DIR}")
        print(f"⚠ Template '{template_id}' not found. Falling back to: {fallback.name}")
        template_id = fallback.stem
        template_path = fallback
    
    print(f"✓ Template path: {template_path}")
    
    # 2. 입력 검증
    print(f"\n[2/4] Validating inputs...")
    valid, error_msg = validate_swap_inputs(user_path, str(template_path))
    if not valid:
        raise ValueError(f"Validation failed: {error_msg}")
    print("✓ Inputs validated")
    
    # 3. FaceSwap Agent: 얼굴 교체
    print(f"\n[3/4] FaceSwap Agent")
    try:
        swapped_img = swap_user_to_template(user_path, str(template_path))
    except Exception as e:
        print(f"✗ Face swap failed: {e}")
        raise
    
    # 4. Finalizer Agent: 최종 마무리
    print(f"\n[4/4] Finalizer Agent")
    final_img = finalize(
        swapped_img, 
        caption=caption,
        add_wm=add_watermark,
        max_size=max_size
    )
    
    print("\n" + "="*60)
    print("✅ MemeFusion Pipeline Complete!")
    print("="*60)
    
    return final_img, template_id


def run_pipeline_with_template_id(
    user_path: str,
    template_id: str,
    caption: str = "",
    add_watermark: bool = True,
    max_size: int = 1024
) -> Tuple[Image.Image, str]:
    """
    템플릿 ID를 직접 지정하여 파이프라인을 실행합니다.
    
    Args:
        user_path: 사용자 얼굴 이미지 경로
        template_id: 템플릿 ID
        caption: 추가할 자막
        add_watermark: 워터마크 추가 여부
        max_size: 최대 이미지 크기
        
    Returns:
        Tuple[Image.Image, str]: (최종 이미지, 템플릿 ID)
    """
    print("\n" + "="*60)
    print("🎭 MemeFusion Pipeline Starting (Direct Template)...")
    print("="*60)
    
    # 템플릿 파일 찾기
    template_path = _find_template_path(template_id)
    if template_path is None:
        raise ValueError(f"Template not found: {template_id}")
    
    print(f"✓ Using template: {template_id}")
    print(f"✓ Template path: {template_path}")
    
    # 입력 검증
    valid, error_msg = validate_swap_inputs(user_path, str(template_path))
    if not valid:
        raise ValueError(f"Validation failed: {error_msg}")
    
    # 얼굴 교체
    swapped_img = swap_user_to_template(user_path, str(template_path))
    
    # 최종 마무리
    final_img = finalize(
        swapped_img,
        caption=caption,
        add_wm=add_watermark,
        max_size=max_size
    )
    
    print("\n" + "="*60)
    print("✅ MemeFusion Pipeline Complete!")
    print("="*60)
    
    return final_img, template_id


def _find_template_path(template_id: str) -> Optional[Path]:
    """
    템플릿 ID로 실제 파일 경로를 찾습니다.
    
    Args:
        template_id: 템플릿 ID
        
    Returns:
        Optional[Path]: 템플릿 파일 경로 (없으면 None)
    """
    # 지원하는 확장자
    extensions = ['.jpg', '.jpeg', '.png', '.webp']
    
    for ext in extensions:
        template_path = TEMPLATE_DIR / f"{template_id}{ext}"
        if template_path.exists():
            return template_path
    
    return None


def _find_any_template_path() -> Optional[Path]:
    """
    템플릿 디렉토리에서 임의의 템플릿 파일 하나를 반환합니다.
    Returns:
        Optional[Path]: 템플릿 파일 경로 (없으면 None)
    """
    if not TEMPLATE_DIR.exists():
        return None
    allowed_suffixes = {'.jpg', '.jpeg', '.png', '.webp'}
    for p in sorted(TEMPLATE_DIR.iterdir()):
        if p.is_file() and p.suffix.lower() in allowed_suffixes:
            return p
    return None


def get_available_templates() -> list[dict]:
    """
    사용 가능한 모든 템플릿 정보를 반환합니다.
    
    Returns:
        list[dict]: 템플릿 정보 리스트
    """
    from .selector import get_template_description
    
    templates = []
    
    if not TEMPLATE_DIR.exists():
        return templates
    
    # 이미지 파일 찾기
    for img_file in TEMPLATE_DIR.glob("*"):
        if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.webp']:
            template_id = img_file.stem
            templates.append({
                'id': template_id,
                'path': str(img_file),
                'name': template_id.replace('_', ' ').title(),
                'description': get_template_description(template_id)
            })
    
    return templates

