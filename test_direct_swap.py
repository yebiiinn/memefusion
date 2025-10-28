#!/usr/bin/env python3
"""
직접 얼굴 교체 테스트 스크립트
백엔드를 거치지 않고 직접 테스트합니다.
"""
from pathlib import Path
import sys

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents.faceswap import swap_user_to_template
from agents.finalizer import finalize
from PIL import Image

def test_swap(user_image_path: str, template_image_path: str, output_path: str = "test_result.png"):
    """
    직접 얼굴 교체 테스트
    
    Args:
        user_image_path: 사용자 얼굴 이미지 경로
        template_image_path: 밈 템플릿 이미지 경로
        output_path: 결과 저장 경로
    """
    print("\n" + "="*60)
    print("🎭 MemeFusion Direct Test")
    print("="*60)
    
    print(f"\n📸 User image: {user_image_path}")
    print(f"🎬 Template: {template_image_path}")
    
    # 파일 존재 확인
    if not Path(user_image_path).exists():
        print(f"❌ User image not found: {user_image_path}")
        return False
    
    if not Path(template_image_path).exists():
        print(f"❌ Template image not found: {template_image_path}")
        return False
    
    print("\n🔄 Starting face swap...")
    
    try:
        # 1. 얼굴 교체
        print("Step 1: Swapping faces...")
        swapped_img = swap_user_to_template(user_image_path, template_image_path)
        print("✓ Face swap completed!")
        
        # 2. 최종 마무리
        print("\nStep 2: Finalizing...")
        final_img = finalize(
            swapped_img,
            caption="Test Result",
            add_wm=True,
            max_size=1024
        )
        print("✓ Finalization completed!")
        
        # 3. 저장
        print(f"\nStep 3: Saving to {output_path}...")
        final_img.save(output_path)
        print(f"✓ Saved successfully!")
        
        print("\n" + "="*60)
        print("✅ TEST SUCCESSFUL!")
        print(f"📁 Result: {Path(output_path).absolute()}")
        print("="*60)
        
        return True
        
    except ValueError as e:
        print(f"\n❌ ValueError: {e}")
        print("\n💡 Common causes:")
        print("   - No face found in the image")
        print("   - Face is too small or unclear")
        print("   - Image is side profile or obscured")
        return False
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Test face swap directly")
    parser.add_argument("user_image", help="Path to your face photo")
    parser.add_argument("template_image", help="Path to meme template")
    parser.add_argument("-o", "--output", default="test_result.png", help="Output path")
    
    args = parser.parse_args()
    
    success = test_swap(args.user_image, args.template_image, args.output)
    sys.exit(0 if success else 1)

