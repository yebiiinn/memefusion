"""
Finalizer Agent
얼굴 교체가 완료된 이미지에 자막, 워터마크 등을 추가하여 최종 결과물을 만듭니다.
"""
from PIL import Image
from tools.image_ops import add_caption, add_watermark, resize_image
from typing import Optional


def finalize(
    img: Image.Image, 
    caption: str = "", 
    add_wm: bool = True,
    max_size: int = 1024
) -> Image.Image:
    """
    최종 이미지를 생성합니다.
    
    Args:
        img: 얼굴이 교체된 이미지
        caption: 추가할 자막 (선택)
        add_wm: 워터마크 추가 여부
        max_size: 최대 이미지 크기
        
    Returns:
        Image: 최종 완성된 이미지
    """
    print("\n✨ Finalizing image...")
    
    # 1. 이미지 크기 조정
    img = resize_image(img, max_size=max_size)
    print(f"✓ Resized to {img.size}")
    
    # 2. 자막 추가
    if caption and caption.strip() != "":
        # 부적절한 콘텐츠 필터링
        if not _is_appropriate_caption(caption):
            print("⚠ Warning: Inappropriate caption detected, skipping...")
        else:
            img = add_caption(img, caption)
            print(f"✓ Added caption: {caption}")
    
    # 3. 워터마크 추가
    if add_wm:
        img = add_watermark(img, "MemeFusion")
        print("✓ Added watermark")
    
    print("✓ Finalization complete!")
    
    return img


def _is_appropriate_caption(caption: str) -> bool:
    """
    자막이 적절한지 검사합니다 (안전 정책).
    
    Args:
        caption: 검사할 자막
        
    Returns:
        bool: 적절한 자막인지 여부
    """
    # 부적절한 키워드 목록
    inappropriate_keywords = [
        # 욕설
        "시발", "개새끼", "미친놈", "병신", "좆",
        # 혐오 표현
        "혐오", "차별", "인종", "성차별",
        # 기타
        "살인", "자살", "폭탄", "테러",
        # 영문
        "fuck", "shit", "damn", "bitch", "asshole"
    ]
    
    caption_lower = caption.lower()
    
    for keyword in inappropriate_keywords:
        if keyword in caption_lower:
            return False
    
    return True


def batch_finalize(
    images: list[Image.Image],
    captions: list[str] = None,
    add_wm: bool = True,
    max_size: int = 1024
) -> list[Image.Image]:
    """
    여러 이미지를 일괄 처리합니다.
    
    Args:
        images: 이미지 리스트
        captions: 자막 리스트 (None이면 자막 없음)
        add_wm: 워터마크 추가 여부
        max_size: 최대 이미지 크기
        
    Returns:
        list[Image.Image]: 최종 처리된 이미지 리스트
    """
    if captions is None:
        captions = [""] * len(images)
    
    results = []
    for i, (img, caption) in enumerate(zip(images, captions)):
        print(f"\nProcessing image {i+1}/{len(images)}...")
        result = finalize(img, caption, add_wm, max_size)
        results.append(result)
    
    return results


def add_custom_overlay(
    img: Image.Image,
    overlay_path: str,
    position: tuple = (0, 0),
    opacity: float = 1.0
) -> Image.Image:
    """
    커스텀 오버레이 이미지를 추가합니다 (확장 기능).
    
    Args:
        img: 기본 이미지
        overlay_path: 오버레이 이미지 경로
        position: 오버레이 위치 (x, y)
        opacity: 투명도 (0.0 ~ 1.0)
        
    Returns:
        Image: 오버레이가 추가된 이미지
    """
    img = img.convert("RGBA")
    overlay = Image.open(overlay_path).convert("RGBA")
    
    # 투명도 조정
    if opacity < 1.0:
        alpha = overlay.split()[3]
        alpha = alpha.point(lambda p: int(p * opacity))
        overlay.putalpha(alpha)
    
    # 오버레이 합성
    img.paste(overlay, position, overlay)
    
    return img.convert("RGB")


def create_comparison_image(
    original: Image.Image,
    swapped: Image.Image,
    labels: tuple = ("Original", "MemeFusion")
) -> Image.Image:
    """
    원본과 교체된 이미지를 나란히 비교하는 이미지를 생성합니다.
    
    Args:
        original: 원본 이미지
        swapped: 교체된 이미지
        labels: (원본 라벨, 교체 라벨)
        
    Returns:
        Image: 비교 이미지
    """
    from PIL import ImageDraw, ImageFont
    
    # 같은 높이로 맞추기
    w1, h1 = original.size
    w2, h2 = swapped.size
    
    target_height = min(h1, h2, 800)
    
    new_w1 = int(w1 * target_height / h1)
    new_w2 = int(w2 * target_height / h2)
    
    img1 = original.resize((new_w1, target_height), Image.Resampling.LANCZOS)
    img2 = swapped.resize((new_w2, target_height), Image.Resampling.LANCZOS)
    
    # 새 캔버스 생성
    padding = 20
    total_width = new_w1 + new_w2 + padding * 3
    total_height = target_height + padding * 3
    
    canvas = Image.new("RGB", (total_width, total_height), (240, 240, 240))
    
    # 이미지 붙이기
    canvas.paste(img1, (padding, padding * 2))
    canvas.paste(img2, (new_w1 + padding * 2, padding * 2))
    
    # 라벨 추가
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 20)
    except:
        font = ImageFont.load_default()
    
    draw.text((padding + new_w1//2, 5), labels[0], fill=(0, 0, 0), font=font, anchor="mt")
    draw.text((new_w1 + padding * 2 + new_w2//2, 5), labels[1], fill=(0, 0, 0), font=font, anchor="mt")
    
    return canvas

