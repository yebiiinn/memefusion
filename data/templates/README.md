# Meme Templates Directory

이 디렉토리에 밈 템플릿 이미지를 저장하세요.

## 템플릿 추가 방법

### 1. 파일 명명 규칙

파일명은 템플릿 ID로 사용됩니다. 언더스코어(_)로 단어를 구분하세요.

예시:
- `distracted_boyfriend.jpg` → 템플릿 ID: "distracted_boyfriend"
- `surprised_pikachu.png` → 템플릿 ID: "surprised_pikachu"
- `is_this_a_pigeon.jpg` → 템플릿 ID: "is_this_a_pigeon"

### 2. 지원 파일 형식

- JPG / JPEG
- PNG
- WEBP

### 3. 이미지 요구사항

✅ **필수사항**:
- 명확한 얼굴이 1개 이상 포함되어야 함
- 얼굴이 정면 또는 측면에서 잘 보여야 함
- 최소 해상도: 400x400 픽셀

✅ **권장사항**:
- 해상도: 800x600 ~ 1920x1080
- 얼굴 크기: 전체 이미지의 20% 이상
- 조명이 좋고 선명한 이미지

❌ **피해야 할 것**:
- 흐릿하거나 저화질 이미지
- 얼굴이 너무 작거나 가려진 이미지
- 얼굴이 없는 이미지

### 4. 템플릿 예시

프로젝트에 포함할 수 있는 유명 밈 템플릿:

1. **distracted_boyfriend.jpg**
   - 설명: 주의가 산만한 남자친구
   - 용도: 선택의 갈등, 재미있는 상황

2. **surprised_pikachu.png**
   - 설명: 놀란 피카츄
   - 용도: 충격, 놀람

3. **is_this_a_pigeon.jpg**
   - 설명: "이게 비둘기인가요?"
   - 용도: 잘못된 판단, 진지한 질문

4. **roll_safe.jpg**
   - 설명: 생각하는 남자 (머리를 가리키는)
   - 용도: 똑똑한 계획, 아이디어

5. **success_kid.jpg**
   - 설명: 성공한 아이
   - 용도: 성공, 기쁨

6. **sad_keanu.jpg**
   - 설명: 슬픈 키아누 리브스
   - 용도: 슬픔, 우울

7. **confused_nick_young.jpg**
   - 설명: 혼란스러운 닉 영 (물음표)
   - 용도: 혼란, 당황

8. **angry_woman_cat.jpg**
   - 설명: 화난 여자와 고양이
   - 용도: 논쟁, 화남

9. **today_is_over.jpg**
   - 설명: "오늘은 여기까지" (작업 마무리)
   - 용도: 종료, 마무리

10. **drake_hotline_bling.jpg**
    - 설명: 드레이크 거부/승인
    - 용도: 선택, 비교

## 템플릿 다운로드 방법

### 저작권 주의사항

⚠️ **중요**: 밈 이미지는 저작권의 보호를 받을 수 있습니다. 교육 목적 또는 페어유즈(fair use) 범위 내에서만 사용하세요.

### 무료 밈 이미지 소스

1. **Know Your Meme** (https://knowyourmeme.com/)
   - 밈의 유래와 원본 이미지 제공
   - 교육 목적으로 사용 가능

2. **Imgflip** (https://imgflip.com/memetemplates)
   - 다양한 밈 템플릿 제공
   - 다운로드 가능

3. **직접 생성**
   - 자신의 사진으로 템플릿 제작
   - 저작권 문제 없음

### 이미지 다운로드 및 배치

```bash
# 예시: wget을 사용한 다운로드 (URL은 예시)
cd data/templates/

# 이미지 다운로드 (실제 URL로 교체 필요)
wget -O distracted_boyfriend.jpg "https://example.com/meme.jpg"
wget -O surprised_pikachu.png "https://example.com/pikachu.png"
```

또는 직접 이미지를 이 폴더에 복사하세요.

## 템플릿 테스트

새 템플릿을 추가한 후:

1. **백엔드 API로 확인**:
```bash
curl http://localhost:8000/templates/
```

2. **Streamlit UI에서 확인**:
- 앱 실행 후 "Manual" 모드에서 템플릿 목록 확인

3. **파이썬 스크립트로 테스트**:
```python
from agents.pipeline import get_available_templates

templates = get_available_templates()
for tpl in templates:
    print(f"{tpl['id']}: {tpl['name']}")
```

## selector.py 업데이트

새 템플릿을 힌트 시스템에 연결하려면 `agents/selector.py`를 수정하세요:

```python
BASIC_TEMPLATES: Dict[str, str] = {
    "funny": "distracted_boyfriend",
    "surprised": "surprised_pikachu",
    # 새 템플릿 추가
    "your_hint": "your_template_id",
}
```

## 샘플 이미지 생성 (테스트용)

얼굴 이미지를 구할 수 없는 경우, 테스트용 플레이스홀더 생성:

```python
from PIL import Image, ImageDraw, ImageFont

# 간단한 테스트 템플릿 생성
img = Image.new('RGB', (800, 600), color=(200, 200, 255))
draw = ImageDraw.Draw(img)

# 원형 얼굴 그리기 (테스트용)
draw.ellipse([250, 150, 550, 450], fill=(255, 200, 180), outline=(0, 0, 0), width=3)
draw.ellipse([320, 220, 380, 280], fill=(100, 50, 30))  # 왼쪽 눈
draw.ellipse([420, 220, 480, 280], fill=(100, 50, 30))  # 오른쪽 눈
draw.arc([320, 320, 480, 400], start=0, end=180, fill=(0, 0, 0), width=3)  # 입

img.save('data/templates/test_template.jpg')
print("Test template created!")
```

**주의**: 이런 단순한 그림은 InsightFace가 얼굴로 인식하지 못할 수 있습니다. 실제 사람 얼굴 사진을 사용하세요.

## 현재 템플릿 목록

이 디렉토리에 있는 템플릿:

```bash
# 터미널에서 확인
ls -la data/templates/
```

현재: (이 README 파일만 존재)

## 다음 단계

1. 원하는 밈 이미지를 이 폴더에 추가
2. 파일명을 규칙에 맞게 설정
3. 백엔드 재시작 (자동 감지됨)
4. Streamlit UI에서 테스트

