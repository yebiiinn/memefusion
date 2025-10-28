"""
FaceSwap Agent
InsightFace와 inswapper_128.onnx를 사용하여 실제 얼굴 교체를 수행합니다.
"""
from tools.insight_loader import load_insight
from PIL import Image
import numpy as np
from typing import Tuple
from tools.image_ops import resize_image


def swap_user_to_template(user_path: str, template_path: str) -> Image.Image:
    """
    사용자 얼굴을 템플릿의 얼굴과 교체합니다.
    
    Args:
        user_path: 사용자 얼굴 이미지 경로
        template_path: 템플릿 이미지 경로
        
    Returns:
        Image: 얼굴이 교체된 이미지
        
    Raises:
        ValueError: 얼굴을 찾을 수 없는 경우
    """
    print(f"\n🔄 Starting face swap...")
    print(f"  User image: {user_path}")
    print(f"  Template: {template_path}")
    
    app, swapper = load_insight()
    
    # 1. 템플릿 이미지 로드 및 얼굴 검출
    tpl_img, tpl_face = _locate_template_face(template_path, app)
    
    # 2. 사용자 이미지 로드 및 얼굴 검출
    # 큰 이미지는 리사이즈하여 처리 속도 및 메모리 사용 절감
    usr_img_pil = Image.open(user_path).convert("RGB")
    usr_img_pil = resize_image(usr_img_pil, max_size=1024)
    usr_img = np.array(usr_img_pil)
    usr_faces = app.get(usr_img)
    
    if not usr_faces or len(usr_faces) == 0:
        raise ValueError(f"No face found in user image: {user_path}")
    
    # 가장 신뢰도 높은 얼굴 선택
    usr_faces.sort(key=lambda f: f.det_score, reverse=True)
    usr_face = usr_faces[0]
    
    print(f"✓ Found user face (confidence: {usr_face.det_score:.2f})")
    
    # 3. 얼굴 교체 수행
    print("🔄 Performing face swap...")
    try:
        # inswapper를 사용한 실제 얼굴 교체
        result = swapper.get(tpl_img, tpl_face, usr_face, paste_back=True)
        print("✓ Face swap completed successfully!")
        
        return Image.fromarray(result)
    except Exception as e:
        print(f"✗ Face swap failed: {e}")
        raise ValueError(f"Face swap failed: {e}")


def _locate_template_face(template_path: str, app) -> Tuple[np.ndarray, object]:
    """
    템플릿 이미지에서 교체할 대상 얼굴을 찾습니다.
    
    Args:
        template_path: 템플릿 이미지 경로
        app: InsightFace 앱
        
    Returns:
        Tuple[np.ndarray, Face]: (이미지 배열, 얼굴 객체)
    """
    # 큰 템플릿 이미지는 리사이즈하여 검출 속도 개선
    tpl_pil = Image.open(template_path).convert("RGB")
    tpl_pil = resize_image(tpl_pil, max_size=1024)
    img = np.array(tpl_pil)
    faces = app.get(img)
    
    if not faces or len(faces) == 0:
        raise ValueError(f"No face found in template: {template_path}")
    
    # 가장 큰 얼굴 선택 (밈의 주체)
    faces.sort(
        key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]),
        reverse=True
    )
    
    main_face = faces[0]
    print(f"✓ Found template face (bbox: {main_face.bbox})")
    
    return img, main_face


def swap_multiple_faces(user_path: str, template_path: str, face_indices: list = None) -> Image.Image:
    """
    템플릿의 여러 얼굴을 교체합니다 (확장 기능).
    
    Args:
        user_path: 사용자 얼굴 이미지 경로
        template_path: 템플릿 이미지 경로
        face_indices: 교체할 얼굴 인덱스 리스트 (None이면 모든 얼굴)
        
    Returns:
        Image: 얼굴들이 교체된 이미지
    """
    app, swapper = load_insight()
    
    # 템플릿 로드
    tpl_img = np.array(Image.open(template_path).convert("RGB"))
    tpl_faces = app.get(tpl_img)
    
    if not tpl_faces or len(tpl_faces) == 0:
        raise ValueError(f"No face found in template: {template_path}")
    
    # 사용자 얼굴 로드
    usr_img = np.array(Image.open(user_path).convert("RGB"))
    usr_faces = app.get(usr_img)
    
    if not usr_faces or len(usr_faces) == 0:
        raise ValueError(f"No face found in user image: {user_path}")
    
    usr_face = sorted(usr_faces, key=lambda f: f.det_score, reverse=True)[0]
    
    # 교체할 얼굴들 선택
    if face_indices is None:
        # 모든 얼굴 교체
        faces_to_swap = tpl_faces
    else:
        # 지정된 인덱스의 얼굴만 교체
        faces_to_swap = [tpl_faces[i] for i in face_indices if i < len(tpl_faces)]
    
    # 순차적으로 얼굴 교체
    result_img = tpl_img.copy()
    for tpl_face in faces_to_swap:
        result_img = swapper.get(result_img, tpl_face, usr_face, paste_back=True)
    
    return Image.fromarray(result_img)


def validate_swap_inputs(user_path: str, template_path: str) -> Tuple[bool, str]:
    """
    얼굴 교체 입력의 유효성을 검사합니다.
    
    Args:
        user_path: 사용자 이미지 경로
        template_path: 템플릿 이미지 경로
        
    Returns:
        Tuple[bool, str]: (유효한지 여부, 오류 메시지)
    """
    import os
    
    if not os.path.exists(user_path):
        return False, f"User image not found: {user_path}"
    
    if not os.path.exists(template_path):
        return False, f"Template image not found: {template_path}"
    
    try:
        Image.open(user_path)
    except Exception as e:
        return False, f"Invalid user image: {e}"
    
    try:
        Image.open(template_path)
    except Exception as e:
        return False, f"Invalid template image: {e}"
    
    return True, ""

