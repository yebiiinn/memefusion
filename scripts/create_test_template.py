"""
테스트용 템플릿 이미지 생성 스크립트

실제 밈 이미지를 구할 수 없을 때, 기본적인 테스트를 위한
플레이스홀더 이미지를 생성합니다.

주의: 이 스크립트로 생성된 단순한 그림은 InsightFace가
얼굴로 인식하지 못할 수 있습니다. 실제 사용 시에는
진짜 사람 얼굴 사진을 사용하세요.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path


def create_placeholder_template(
    output_path: str,
    width: int = 800,
    height: int = 600,
    text: str = "Placeholder Template"
):
    """
    플레이스홀더 템플릿 이미지를 생성합니다.
    
    Args:
        output_path: 저장할 파일 경로
        width: 이미지 너비
        height: 이미지 높이
        text: 표시할 텍스트
    """
    # 배경 생성
    img = Image.new('RGB', (width, height), color=(220, 220, 240))
    draw = ImageDraw.Draw(img)
    
    # 얼굴 영역 그리기 (원형)
    face_size = min(width, height) // 2
    face_x = width // 2
    face_y = height // 2
    
    # 얼굴 (살색 원)
    draw.ellipse(
        [
            face_x - face_size // 2,
            face_y - face_size // 2,
            face_x + face_size // 2,
            face_y + face_size // 2
        ],
        fill=(255, 220, 180),
        outline=(100, 100, 100),
        width=3
    )
    
    # 왼쪽 눈
    eye_y = face_y - face_size // 6
    draw.ellipse(
        [
            face_x - face_size // 4 - 20,
            eye_y - 20,
            face_x - face_size // 4 + 20,
            eye_y + 20
        ],
        fill=(50, 30, 20)
    )
    
    # 오른쪽 눈
    draw.ellipse(
        [
            face_x + face_size // 4 - 20,
            eye_y - 20,
            face_x + face_size // 4 + 20,
            eye_y + 20
        ],
        fill=(50, 30, 20)
    )
    
    # 입 (미소)
    mouth_y = face_y + face_size // 6
    draw.arc(
        [
            face_x - 60,
            mouth_y - 20,
            face_x + 60,
            mouth_y + 40
        ],
        start=0,
        end=180,
        fill=(100, 50, 50),
        width=3
    )
    
    # 텍스트 추가
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 24)
    except:
        font = ImageFont.load_default()
    
    text_bbox = draw.textbbox((0, 0), text, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    text_x = (width - text_width) // 2
    text_y = height - 60
    
    draw.text((text_x, text_y), text, fill=(80, 80, 80), font=font)
    
    # 경고 메시지
    warning = "⚠ PLACEHOLDER - Use real photo"
    try:
        warning_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 14)
    except:
        warning_font = ImageFont.load_default()
    
    draw.text((10, 10), warning, fill=(200, 0, 0), font=warning_font)
    
    # 저장
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path)
    
    print(f"✓ Created placeholder template: {output_path}")


def create_all_test_templates():
    """모든 테스트 템플릿 생성"""
    template_dir = Path(__file__).parent.parent / "data" / "templates"
    
    templates = [
        ("test_funny.jpg", "Funny Meme"),
        ("test_serious.jpg", "Serious Meme"),
        ("test_happy.jpg", "Happy Meme"),
    ]
    
    for filename, text in templates:
        output_path = template_dir / filename
        create_placeholder_template(str(output_path), text=text)
    
    print("\n" + "="*60)
    print("✅ All test templates created!")
    print("="*60)
    print("\n⚠ IMPORTANT:")
    print("These are placeholder images for testing structure only.")
    print("InsightFace may NOT detect faces in these simple drawings.")
    print("For actual use, please use real photos with clear faces.")
    print("\nRecommended sources:")
    print("- Your own photos")
    print("- Stock photo websites (with proper licensing)")
    print("- Know Your Meme (https://knowyourmeme.com/)")
    print("="*60)


if __name__ == "__main__":
    create_all_test_templates()

