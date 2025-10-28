# Getting Started with MemeFusion 🎬

완전 초보자를 위한 단계별 시작 가이드입니다.

## ✅ 체크리스트

시작하기 전에 다음 항목을 확인하세요:

- [ ] Python 3.8 이상 설치됨
- [ ] 5GB 이상의 여유 디스크 공간
- [ ] 인터넷 연결 (모델 다운로드용)
- [ ] 터미널/명령 프롬프트 사용 가능

## 📍 당신은 어디에 있나요?

### 1단계: 프로젝트 위치 확인

터미널을 열고 프로젝트 디렉토리로 이동:

```bash
cd /Users/jennyahn/Desktop/과제/AI\ 응용사례_공훈의\ 대표님/memefusion
```

현재 위치 확인:
```bash
pwd
# 출력: /Users/jennyahn/Desktop/과제/AI 응용사례_공훈의 대표님/memefusion
```

파일 목록 확인:
```bash
ls
# README.md, requirements.txt 등이 보여야 함
```

---

## 🔧 2단계: 설치

### 자동 설치 (권장)

```bash
# 스크립트에 실행 권한 부여
chmod +x setup.sh

# 설치 실행
./setup.sh
```

설치가 완료되면 다음과 같은 메시지가 표시됩니다:
```
✅ Setup Complete!
```

### 수동 설치 (자동 설치 실패 시)

```bash
# 1. 가상환경 생성
python3 -m venv .venv

# 2. 가상환경 활성화
source .venv/bin/activate  # Mac/Linux
# 또는
.venv\Scripts\activate     # Windows

# 3. pip 업그레이드
pip install --upgrade pip

# 4. 패키지 설치
pip install -r requirements.txt

# 5. 디렉토리 생성
mkdir -p data/templates outputs
```

### 설치 확인

```bash
python verify_setup.py
```

모든 체크가 통과하면 ✅ 표시가 나타납니다.

---

## 🖼️ 3단계: 템플릿 이미지 추가

**중요**: 프로그램이 작동하려면 템플릿 이미지가 필요합니다!

### 옵션 A: 자신의 사진 사용 (가장 간단)

```bash
# 얼굴이 보이는 자신의 사진을 복사
cp ~/Pictures/my_photo.jpg data/templates/test_face.jpg
```

### 옵션 B: 인터넷에서 밈 다운로드

1. 브라우저에서 https://knowyourmeme.com/ 방문
2. 유명한 밈 검색 (예: "Distracted Boyfriend")
3. 이미지 다운로드
4. `data/templates/` 폴더에 저장
5. 파일명을 영문으로 변경 (예: `distracted_boyfriend.jpg`)

### 옵션 C: 테스트 플레이스홀더 생성

```bash
python scripts/create_test_template.py
```

**주의**: 이 방법은 단순한 그림을 생성하므로 얼굴 인식이 안 될 수 있습니다.

### 템플릿 확인

```bash
ls data/templates/
# .jpg 또는 .png 파일이 1개 이상 보여야 함
```

---

## 🚀 4단계: 프로그램 실행

### 백엔드 시작 (터미널 1)

```bash
# 실행 권한 부여
chmod +x run_backend.sh

# 백엔드 실행
./run_backend.sh
```

또는 수동으로:
```bash
source .venv/bin/activate
uvicorn backend.main:app --reload --port 8000
```

**성공 메시지**:
```
🚀 MemeFusion API Starting...
INFO:     Uvicorn running on http://127.0.0.1:8000
```

❗ **이 터미널 창을 닫지 마세요!** 백엔드가 계속 실행되어야 합니다.

### 프론트엔드 시작 (터미널 2)

**새 터미널 창을 열고**:

```bash
# 프로젝트 디렉토리로 이동
cd /Users/jennyahn/Desktop/과제/AI\ 응용사례_공훈의\ 대표님/memefusion

# 실행 권한 부여
chmod +x run_frontend.sh

# 프론트엔드 실행
./run_frontend.sh
```

또는 수동으로:
```bash
source .venv/bin/activate
streamlit run app/app.py
```

**브라우저가 자동으로 열립니다**: http://localhost:8501

---

## 🎭 5단계: 첫 밈 만들기

### 웹 인터페이스 사용

1. **사진 업로드**
   - "Upload Your Photo" 섹션에서 사진 선택
   - 얼굴이 명확히 보이는 정면 사진 사용

2. **스타일 선택**
   - "Auto (Hint-based)" 모드 선택
   - 분위기 선택 (예: "funny", "serious")

3. **자막 추가** (선택)
   - "Caption (Optional)" 입력란에 텍스트 입력
   - 예: "When you finish your AI project"

4. **생성!**
   - "Create MemeFusion!" 버튼 클릭
   - 3-10초 대기 (처음에는 모델 로딩으로 더 걸릴 수 있음)

5. **결과 확인**
   - 완성된 밈이 표시됩니다
   - "Download Image" 버튼으로 다운로드

### 첫 실행 시 주의사항

⏳ **처음 실행하면 시간이 걸립니다**

첫 실행 시 AI 모델이 자동으로 다운로드됩니다:
- buffalo_l 모델 (~300MB)
- inswapper_128.onnx (~500MB)

총 ~800MB가 다운로드되므로 **3-5분** 정도 걸릴 수 있습니다.

터미널에 다음과 같은 메시지가 보입니다:
```
Loading InsightFace FaceAnalysis (buffalo_l)...
Loading inswapper_128.onnx model...
```

**인내심을 가지고 기다리세요!** 모델이 한 번 다운로드되면 다음부터는 빠릅니다.

---

## ✅ 6단계: 작동 확인

### 테스트 체크리스트

- [ ] 백엔드가 실행 중 (터미널에 오류 없음)
- [ ] 프론트엔드가 열림 (http://localhost:8501)
- [ ] 사진 업로드 가능
- [ ] 템플릿 선택 가능
- [ ] "Create MemeFusion!" 버튼 클릭 가능
- [ ] 결과 이미지 생성됨
- [ ] 다운로드 가능

### API 문서 확인

브라우저에서 http://localhost:8000/docs 접속

Swagger UI가 표시되면 백엔드가 정상 작동하는 것입니다.

---

## 🎉 성공!

축하합니다! MemeFusion을 성공적으로 실행했습니다.

### 다음 단계

1. **더 많은 템플릿 추가**
   - [data/templates/README.md](data/templates/README.md) 참조
   - 다양한 밈 이미지 다운로드

2. **다양한 기능 시도**
   - Manual 모드로 특정 템플릿 선택
   - 다양한 자막 추가
   - 여러 사진으로 테스트

3. **코드 이해하기**
   - [docs/agent_definition.md](docs/agent_definition.md) 읽기
   - [agents/](agents/) 폴더의 코드 살펴보기

4. **발표 준비**
   - [docs/PRESENTATION_GUIDE.md](docs/PRESENTATION_GUIDE.md) 참조

---

## ❌ 문제가 생겼나요?

### 일반적인 문제

**"No face found in template"**
→ 템플릿 이미지에 명확한 얼굴이 없습니다. 다른 이미지 사용

**"Connection refused"**
→ 백엔드가 실행 중인지 확인

**"ModuleNotFoundError"**
→ 가상환경이 활성화되었는지 확인: `source .venv/bin/activate`

**"Address already in use"**
→ 이미 실행 중인 프로세스 종료 또는 다른 포트 사용

### 상세한 문제 해결

[TROUBLESHOOTING.md](TROUBLESHOOTING.md) 참조

### 도움 받기

1. `python verify_setup.py` 실행
2. 터미널 출력 확인
3. [INDEX.md](INDEX.md)에서 관련 문서 찾기

---

## 📚 더 알아보기

| 다음에 읽을 문서 | 내용 |
|----------------|------|
| [README.md](README.md) | 전체 프로젝트 개요 |
| [docs/agent_definition.md](docs/agent_definition.md) | 에이전트 상세 설명 |
| [QUICKSTART.md](QUICKSTART.md) | 빠른 참조 가이드 |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | 프로젝트 요약 |

---

## 💡 팁

### 터미널 관리

- **백엔드 터미널**: 항상 실행 중이어야 함
- **프론트엔드 터미널**: 항상 실행 중이어야 함
- **작업 터미널**: 추가 명령어 실행용 (3번째 터미널)

### 종료 방법

각 터미널에서 `Ctrl+C`를 눌러 종료

### 재시작 방법

백엔드와 프론트엔드를 각각 재실행:
```bash
./run_backend.sh
./run_frontend.sh
```

---

**즐거운 밈 제작 되세요! 🎭✨**

문제가 있으면 [TROUBLESHOOTING.md](TROUBLESHOOTING.md)를 확인하세요!

