#!/usr/bin/env python3
"""
MemeFusion Setup Verification Script
설치가 올바르게 되었는지 확인합니다.
"""
import sys
from pathlib import Path

def check_python_version():
    """Python 버전 확인"""
    print("📌 Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} - Need 3.8+")
        return False

def check_directory_structure():
    """디렉토리 구조 확인"""
    print("\n📌 Checking directory structure...")
    
    required_dirs = [
        "app",
        "backend",
        "backend/routers",
        "agents",
        "tools",
        "data/templates",
        "docs",
        "tests",
        "outputs"
    ]
    
    all_ok = True
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"✓ {dir_path}")
        else:
            print(f"✗ {dir_path} - MISSING")
            all_ok = False
    
    return all_ok

def check_required_files():
    """필수 파일 확인"""
    print("\n📌 Checking required files...")
    
    required_files = [
        "requirements.txt",
        "README.md",
        "app/app.py",
        "backend/main.py",
        "agents/selector.py",
        "agents/locator.py",
        "agents/faceswap.py",
        "agents/finalizer.py",
        "agents/pipeline.py",
        "tools/insight_loader.py",
        "tools/image_ops.py",
        "tests/test_swap.py"
    ]
    
    all_ok = True
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print(f"✓ {file_path}")
        else:
            print(f"✗ {file_path} - MISSING")
            all_ok = False
    
    return all_ok

def check_packages():
    """패키지 설치 확인"""
    print("\n📌 Checking installed packages...")
    
    required_packages = {
        "fastapi": "FastAPI",
        "uvicorn": "Uvicorn",
        "streamlit": "Streamlit",
        "langchain": "LangChain",
        "pydantic": "Pydantic",
        "PIL": "Pillow",
        "cv2": "OpenCV",
        "numpy": "NumPy",
        "insightface": "InsightFace",
        "onnxruntime": "ONNX Runtime",
        "requests": "Requests",
        "pytest": "pytest"
    }
    
    all_ok = True
    for package, name in required_packages.items():
        try:
            __import__(package)
            print(f"✓ {name}")
        except ImportError:
            print(f"✗ {name} - NOT INSTALLED")
            all_ok = False
    
    return all_ok

def check_imports():
    """모듈 임포트 확인"""
    print("\n📌 Checking module imports...")
    
    sys.path.insert(0, str(Path.cwd()))
    
    modules = [
        ("agents.selector", "MemeSelector Agent"),
        ("agents.locator", "FaceLocator Agent"),
        ("agents.faceswap", "FaceSwap Agent"),
        ("agents.finalizer", "Finalizer Agent"),
        ("agents.pipeline", "Pipeline Orchestrator"),
        ("tools.insight_loader", "InsightFace Loader"),
        ("tools.image_ops", "Image Operations"),
    ]
    
    all_ok = True
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print(f"✓ {display_name}")
        except Exception as e:
            print(f"✗ {display_name} - ERROR: {e}")
            all_ok = False
    
    return all_ok

def check_templates():
    """템플릿 디렉토리 확인"""
    print("\n📌 Checking templates...")
    
    template_dir = Path("data/templates")
    if not template_dir.exists():
        print("✗ Template directory not found")
        return False
    
    # 이미지 파일 찾기
    image_files = list(template_dir.glob("*.jpg")) + \
                  list(template_dir.glob("*.jpeg")) + \
                  list(template_dir.glob("*.png")) + \
                  list(template_dir.glob("*.webp"))
    
    if len(image_files) == 0:
        print("⚠ No template images found")
        print("  → Add meme template images to data/templates/")
        print("  → See data/templates/README.md for instructions")
        return False
    else:
        print(f"✓ Found {len(image_files)} template(s):")
        for img in image_files[:5]:  # 최대 5개만 표시
            print(f"  - {img.name}")
        if len(image_files) > 5:
            print(f"  ... and {len(image_files) - 5} more")
        return True

def check_env_file():
    """환경 변수 파일 확인"""
    print("\n📌 Checking environment configuration...")
    
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_example.exists():
        print("✗ .env.example not found")
        return False
    else:
        print("✓ .env.example exists")
    
    if env_file.exists():
        print("✓ .env exists")
        return True
    else:
        print("⚠ .env not found (optional)")
        print("  → Copy .env.example to .env if needed")
        return True

def run_basic_tests():
    """기본 기능 테스트"""
    print("\n📌 Running basic functionality tests...")
    
    try:
        from agents.selector import select_template
        result = select_template("funny")
        print(f"✓ Selector test: funny → {result}")
        
        from agents.selector import get_available_hints
        hints = get_available_hints()
        print(f"✓ Available hints: {len(hints)} items")
        
        from tools.image_ops import resize_image
        from PIL import Image
        test_img = Image.new("RGB", (100, 100))
        resized = resize_image(test_img, max_size=50)
        print(f"✓ Image resize test: {resized.size}")
        
        return True
    except Exception as e:
        print(f"✗ Basic tests failed: {e}")
        return False

def main():
    """메인 검증 함수"""
    print("=" * 60)
    print("🎭 MemeFusion Setup Verification")
    print("=" * 60)
    print()
    
    results = []
    
    # 각 검증 단계 실행
    results.append(("Python Version", check_python_version()))
    results.append(("Directory Structure", check_directory_structure()))
    results.append(("Required Files", check_required_files()))
    results.append(("Python Packages", check_packages()))
    results.append(("Module Imports", check_imports()))
    results.append(("Environment Config", check_env_file()))
    results.append(("Template Images", check_templates()))
    results.append(("Basic Tests", run_basic_tests()))
    
    # 결과 요약
    print("\n" + "=" * 60)
    print("📊 Verification Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print("=" * 60)
    print(f"Result: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 All checks passed! Your setup is ready.")
        print("\n📝 Next steps:")
        print("1. Add template images to data/templates/")
        print("2. Start backend: ./run_backend.sh")
        print("3. Start frontend: ./run_frontend.sh")
        print("4. Open http://localhost:8501")
        return 0
    else:
        print(f"\n⚠ {total - passed} check(s) failed.")
        print("Please fix the issues above and run this script again.")
        print("\nFor help, see:")
        print("- README.md")
        print("- QUICKSTART.md")
        print("- docs/agent_definition.md")
        return 1

if __name__ == "__main__":
    sys.exit(main())

