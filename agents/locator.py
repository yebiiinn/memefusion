"""
FaceLocator Agent
템플릿 이미지에서 교체할 대상 얼굴을 검출하고 위치를 파악합니다.
"""
from tools.insight_loader import load_insight
from PIL import Image
import numpy as np
from typing import Tuple, Optional


def locate_main_face(template_path: str) -> Tuple[np.ndarray, object]:
    """
    템플릿 이미지에서 가장 큰 얼굴을 찾습니다.
    
    Args:
        template_path: 템플릿 이미지 파일 경로
        
    Returns:
        Tuple[np.ndarray, Face]: (이미지 배열, 얼굴 객체)
        
    Raises:
        ValueError: 얼굴을 찾을 수 없는 경우
    """
    app, _ = load_insight()
    
    # 이미지 로드
    img = Image.open(template_path).convert("RGB")
    img_array = np.array(img)
    
    # 얼굴 검출
    faces = app.get(img_array)
    
    if not faces or len(faces) == 0:
        raise ValueError(f"No face found in template: {template_path}")
    
    # 가장 큰 얼굴 선택 (밈의 주체)
    faces.sort(
        key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]), 
        reverse=True
    )
    
    main_face = faces[0]
    
    print(f"✓ Found {len(faces)} face(s) in template")
    print(f"✓ Main face bbox: {main_face.bbox}")
    
    return img_array, main_face


def validate_face(face_obj) -> bool:
    """
    검출된 얼굴이 유효한지 검증합니다.
    
    Args:
        face_obj: InsightFace 얼굴 객체
        
    Returns:
        bool: 유효한 얼굴인지 여부
    """
    if face_obj is None:
        return False
    
    # Detection score 확인
    if hasattr(face_obj, 'det_score'):
        if face_obj.det_score < 0.5:
            return False
    
    # Bounding box 확인
    if hasattr(face_obj, 'bbox'):
        bbox = face_obj.bbox
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        
        # 너무 작은 얼굴은 제외
        if width < 50 or height < 50:
            return False
    
    return True


def get_face_info(face_obj) -> dict:
    """
    얼굴 객체의 정보를 딕셔너리로 반환합니다.
    
    Args:
        face_obj: InsightFace 얼굴 객체
        
    Returns:
        dict: 얼굴 정보
    """
    info = {}
    
    if hasattr(face_obj, 'bbox'):
        info['bbox'] = face_obj.bbox.tolist()
        info['width'] = int(face_obj.bbox[2] - face_obj.bbox[0])
        info['height'] = int(face_obj.bbox[3] - face_obj.bbox[1])
    
    if hasattr(face_obj, 'det_score'):
        info['confidence'] = float(face_obj.det_score)
    
    if hasattr(face_obj, 'landmark_2d_106'):
        info['has_landmarks'] = True
    
    if hasattr(face_obj, 'age'):
        info['age'] = int(face_obj.age)
    
    if hasattr(face_obj, 'gender'):
        info['gender'] = 'Male' if face_obj.gender == 1 else 'Female'
    
    return info

