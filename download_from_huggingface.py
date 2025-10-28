#!/usr/bin/env python3
"""
Hugging Face에서 모델 다운로드
GitHub이 막혔을 때 사용합니다.
"""
from pathlib import Path
import urllib.request
import requests
import certifi


def download_progress(block_num, block_size, total_size):
    downloaded = block_num * block_size
    if total_size > 0:
        percent = min(downloaded * 100 / total_size, 100)
        mb_downloaded = downloaded / (1024 * 1024)
        mb_total = total_size / (1024 * 1024)
        print(f"\r🔄 {percent:.1f}% ({mb_downloaded:.1f}MB / {mb_total:.1f}MB)", end='')


def main():
    print("\n🎭 Downloading from Hugging Face...")
    
    # 모델 디렉토리
    home = Path.home()
    model_dir = home / ".insightface" / "models" / "inswapper_128"
    model_dir.mkdir(parents=True, exist_ok=True)
    
    model_path = model_dir / "inswapper_128.onnx"
    
    if model_path.exists():
        print(f"✓ Model already exists!")
        return True
    
    # Hugging Face URL (더 안정적)
    hf_url = "https://huggingface.co/ezioruan/inswapper_128.onnx/resolve/main/inswapper_128.onnx"
    
    print(f"\n📥 Downloading from Hugging Face...")
    print(f"📁 Saving to: {model_path}")
    print(f"⏳ Please wait... (~500MB)")
    
    # 1차 시도: requests + certifi (권장)
    try:
        with requests.get(hf_url, stream=True, timeout=60, headers={"User-Agent": "Mozilla/5.0"}, verify=certifi.where()) as r:
            r.raise_for_status()
            total = int(r.headers.get("content-length", 0))
            downloaded = 0
            chunk_size = 1024 * 1024
            with open(model_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=chunk_size):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total:
                            percent = min(downloaded * 100 / total, 100)
                            print(f"\r🔄 {percent:.1f}% ({downloaded/1024/1024:.1f}MB / {total/1024/1024:.1f}MB)", end='')
        print("\n✅ Download complete!")
        size_mb = model_path.stat().st_size / (1024 * 1024)
        print(f"✓ File size: {size_mb:.1f}MB")
        return True
    except Exception as e_requests:
        print(f"\n⚠ requests download failed: {e_requests}")
        
    # 2차 시도: urllib (시스템 인증서 사용)
    try:
        urllib.request.urlretrieve(hf_url, model_path, reporthook=download_progress)
        print(f"\n✅ Download complete (urllib)!")
        size_mb = model_path.stat().st_size / (1024 * 1024)
        print(f"✓ File size: {size_mb:.1f}MB")
        return True
    except Exception as e_urllib:
        print(f"\n❌ Download failed: {e_urllib}")
        print("\n💡 Try manual download:")
        print(f"   {hf_url}")
        return False


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)


