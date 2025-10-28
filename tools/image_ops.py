"""
이미지 처리 유틸리티
자막, 워터마크 등을 추가하는 기능을 제공합니다.
"""
from PIL import Image, ImageDraw, ImageFont
import os


def add_caption(img: Image.Image, text: str) -> Image.Image:
    """
    이미지 하단에 자막을 추가합니다.
    
    Args:
        img: PIL Image 객체
        text: 추가할 자막 텍스트
        
    Returns:
        Image: 자막이 추가된 이미지
    """
    if not text or text.strip() == "":
        return img
    
    # RGBA 모드로 변환하여 투명도 지원
    img = img.convert("RGBA").copy()
    w, h = img.size
    bar_height = int(h * 0.14)  # 하단 14% 영역
    
    # 반투명 검은색 배경 추가
    overlay = Image.new('RGBA', img.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle([(0, h - bar_height), (w, h)], fill=(0, 0, 0, 170))
    
    # 이미지에 오버레이 합성
    img = Image.alpha_composite(img, overlay)
    
    # 텍스트 추가
    draw = ImageDraw.Draw(img)
    
    # 폰트 설정 (시스템 폰트 사용 시도)
    try:
        font_size = max(20, int(h * 0.04))
        # macOS/Linux
        font_paths = [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "C:\\Windows\\Fonts\\arial.ttf"  # Windows
        ]
        font = None
        for font_path in font_paths:
            if os.path.exists(font_path):
                font = ImageFont.truetype(font_path, font_size)
                break
        if font is None:
            font = ImageFont.load_default()
    except:
        font = ImageFont.load_default()
    
    # 텍스트 위치 계산 (중앙 정렬)
    text_bbox = draw.textbbox((0, 0), text, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    text_x = (w - text_width) // 2
    text_y = h - bar_height + 10
    
    # 텍스트 그리기
    draw.text((text_x, text_y), text, fill=(255, 255, 255, 235), font=font)
    
    return img.convert("RGB")


def add_watermark(img: Image.Image, text: str = "MemeFusion") -> Image.Image:
    """
    이미지 좌상단에 워터마크를 추가합니다.
    
    Args:
        img: PIL Image 객체
        text: 워터마크 텍스트
        
    Returns:
        Image: 워터마크가 추가된 이미지
    """
    img = img.convert("RGBA").copy()
    
    # 워터마크 레이어 생성
    watermark_layer = Image.new('RGBA', img.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(watermark_layer)
    
    # 폰트 설정
    try:
        font_paths = [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "C:\\Windows\\Fonts\\arial.ttf"
        ]
        font = None
        for font_path in font_paths:
            if os.path.exists(font_path):
                font = ImageFont.truetype(font_path, 16)
                break
        if font is None:
            font = ImageFont.load_default()
    except:
        font = ImageFont.load_default()
    
    # 워터마크 그리기 (반투명 흰색)
    draw.text((10, 10), text, fill=(255, 255, 255, 128), font=font)
    
    # 합성
    img = Image.alpha_composite(img, watermark_layer)
    
    return img.convert("RGB")


def resize_image(img: Image.Image, max_size: int = 1024) -> Image.Image:
    """
    이미지를 최대 크기에 맞게 리사이즈합니다 (비율 유지).
    
    Args:
        img: PIL Image 객체
        max_size: 최대 가로/세로 크기
        
    Returns:
        Image: 리사이즈된 이미지
    """
    w, h = img.size
    if w <= max_size and h <= max_size:
        return img
    
    if w > h:
        new_w = max_size
        new_h = int(h * max_size / w)
    else:
        new_h = max_size
        new_w = int(w * max_size / h)
    
    return img.resize((new_w, new_h), Image.Resampling.LANCZOS)

