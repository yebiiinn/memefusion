"""
FastAPI Backend for MemeFusion
얼굴 교체 서비스를 위한 REST API를 제공합니다.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import os

from backend.routers import templates, swap, video_swap
from dotenv import load_dotenv

# 출력 디렉토리 생성
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# FastAPI 앱 생성
app = FastAPI(
    title="MemeFusion API",
    description="Face-swap API for creating personalized memes",
    version="1.0.0"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 특정 도메인으로 제한
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(templates.router, prefix="/templates", tags=["Templates"])
app.include_router(swap.router, prefix="/swap", tags=["Face Swap"])
app.include_router(video_swap.router, prefix="/swap_video", tags=["Video Face Swap"])

# 정적 파일 서빙 (결과 이미지)
if OUTPUT_DIR.exists():
    app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")


@app.get("/")
async def root():
    """
    API 루트 엔드포인트
    """
    return {
        "message": "MemeFusion API",
        "version": "1.0.0",
        "endpoints": {
            "templates": "/templates",
            "swap": "/swap",
            "swap_video": "/swap_video",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """
    헬스 체크 엔드포인트
    """
    return {
        "status": "healthy",
        "service": "MemeFusion",
        "models_loaded": _check_models_loaded()
    }


def _check_models_loaded() -> bool:
    """
    InsightFace 모델이 로드되었는지 확인
    """
    try:
        from tools.insight_loader import _app, _swapper
        return _app is not None and _swapper is not None
    except:
        return False


@app.get("/warmup")
async def warmup_models():
    """
    InsightFace 모델을 미리 로드하여 최초 호출 지연을 방지합니다.
    Returns:
        dict: 로드 상태
    """
    try:
        from tools.insight_loader import load_insight
        app_ins, swapper = load_insight()
        return {
            "status": "ok",
            "face_analysis": app_ins is not None,
            "swapper": swapper is not None
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}


@app.on_event("startup")
async def startup_event():
    """
    애플리케이션 시작 시 실행
    """
    # 환경 변수 로드 (.env)
    try:
        load_dotenv()
    except Exception:
        pass
    print("\n" + "="*60)
    print("🚀 MemeFusion API Starting...")
    print("="*60)
    print(f"Output directory: {OUTPUT_DIR.absolute()}")
    print(f"API docs: http://127.0.0.1:8000/docs")
    print("="*60 + "\n")


@app.on_event("shutdown")
async def shutdown_event():
    """
    애플리케이션 종료 시 실행
    """
    print("\n" + "="*60)
    print("👋 MemeFusion API Shutting down...")
    print("="*60 + "\n")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

