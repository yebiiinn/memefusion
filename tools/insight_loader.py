"""
InsightFace 모델 로더
inswapper_128.onnx 모델을 사용하여 실제 얼굴 교체를 수행합니다.
"""
import insightface
import numpy as np
from insightface.app import FaceAnalysis
from insightface.model_zoo import get_model
from pathlib import Path

_app = None
_swapper = None


def load_insight():
    """
    InsightFace 얼굴 분석 앱과 face swapper 모델을 로드합니다.
    
    Returns:
        tuple: (FaceAnalysis app, face swapper model)
    """
    global _app, _swapper
    
    if _app is None:
        print("Loading InsightFace FaceAnalysis (buffalo_l)...")
        _app = FaceAnalysis(name="buffalo_l")
        # CPU 모드: ctx_id=-1, GPU 모드: ctx_id=0
        # 탐지 해상도를 512로 낮춰 초기 로딩 및 검출 속도 개선
        _app.prepare(ctx_id=-1, det_size=(512, 512))
        print("FaceAnalysis loaded successfully!")
    
    if _swapper is None:
        print("Loading inswapper_128.onnx model...")
        # 수동 다운로드된 경로 우선 사용
        home = Path.home()
        candidate_paths = [
            home / ".insightface" / "models" / "inswapper_128.onnx",
            home / ".insightface" / "models" / "inswapper_128" / "inswapper_128.onnx",
        ]
        model_path = None
        for p in candidate_paths:
            if p.exists():
                model_path = p
                break
        if model_path is not None:
            _swapper = get_model(str(model_path))
        else:
            # 경로에 없으면 다운로드 시도 (네트워크 필요)
            _swapper = get_model('inswapper_128.onnx', download=False, download_zip=False)
        print("Face swapper model loaded successfully!")
    
    return _app, _swapper


def get_face_analysis():
    """
    얼굴 분석 앱만 반환합니다.
    
    Returns:
        FaceAnalysis: insightface 얼굴 분석 앱
    """
    app, _ = load_insight()
    return app


def get_face_swapper():
    """
    얼굴 교체 모델만 반환합니다.
    
    Returns:
        Face swapper model
    """
    _, swapper = load_insight()
    return swapper

