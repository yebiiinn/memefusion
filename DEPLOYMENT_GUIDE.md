# 🚀 배포 가이드

MemeFusion을 링크로 배포하는 방법입니다.

## 1. Streamlit 웹앱 배포 (가장 쉬움) ⭐

### Streamlit Cloud 사용 (무료)

1. **GitHub 저장소 생성**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/yourusername/memefusion.git
   git push -u origin main
   ```

2. **Streamlit Cloud에 배포**
   - https://streamlit.io/cloud 접속
   - GitHub 계정으로 로그인
   - "New app" 클릭
   - 저장소 선택
   - Main file path: `app/app.py`
   - Deploy!

3. **링크 공유**
   ```
   https://yourusername-memefusion.streamlit.app
   ```

**장점:**
- ✅ 설치 불필요
- ✅ 링크만 공유하면 됨
- ✅ 무료
- ✅ 자동 배포

**단점:**
- ⚠️ Backend도 Streamlit에서 실행 (느릴 수 있음)
- ⚠️ 무료 플랜 제한 있음

### Streamlit + Render Backend

**더 빠른 성능을 원한다면:**

1. **Backend를 Render에 배포**
   - https://render.com 접속
   - "New +" → "Web Service"
   - GitHub 저장소 연결
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT kl`
   - Environment Variables 추가:
     ```
     PYTHON_VERSION=3.11
     ```
   - Deploy!

2. **Streamlit에서 Render Backend 연결**
   `app/app.py` 수정:
   ```python
   # 배포 환경 확인
   import os
   BACKEND_URL = os.getenv('BACKEND_URL', 'http://localhost:8000')
   ```

3. **두 개 모두 배포**
   - Render: Backend API (https://memefusion.onrender.com)
   - Streamlit Cloud: Frontend (https://memefusion.streamlit.app)

## 2. Flutter Web (모바일 앱을 웹으로)

### 빌드 및 배포

1. **Flutter Web 빌드**
   ```bash
   cd mobile_flutter
   flutter build web
   ```

2. **Netlify에 배포 (무료)**
   - https://netlify.com 접속
   - "Add new site" → "Deploy manually"
   - `build/web` 폴더를 드래그 앤 드롭

3. **링크 공유**
   ```
   https://yourname.netlify.app
   ```

**장점:**
- ✅ 모바일 앱과 동일한 UI
- ✅ 설치 불필요
- ✅ 반응형 디자인

**단점:**
- ⚠️ Backend 연결 설정 필요
- ⚠️ 파일 업로드 용량 제한

## 3. All-in-One 배포 (Heroku - 유료)

### Heroku 사용

1. **Heroku CLI 설치**
   ```bash
   brew tap heroku/brew && brew install heroku
   ```

2. **Procfile 생성**
   ```
   web: uvicorn backend.main:app --host 0.0.0.0 --port $PORT
   worker: streamlit run app/app.py --server.port $PORT --server.address 0.0.0.0
   ```

3. **Heroku 배포**
   ```bash
   heroku create memefusion
   git push heroku main
   heroku ps:scale web=1 worker=1
   ```

**장점:**
- ✅ 모든 게 한 곳에
- ✅ 자동 스케일링

**단점:**
- ⚠️ 무료 플랜 없음 ($7/월)

## 4. 추천 배포 조합

### 초보용 (무료):
```
Streamlit Cloud (Frontend + Backend)
→ https://memefusion.streamlit.app
```

### 프로용 (추천):
```
Render (Backend API) + Streamlit Cloud (Frontend)
→ 더 빠르고 안정적
```

### 모바일 느낌으로:
```
Render (Backend) + Netlify (Flutter Web)
→ 앱처럼 printf찍는 느낌
```

## 5. 빠른 체크리스트

### Streamlit Cloud 배포
- [ ] GitHub에 코드 업로드
- [ ] Streamlit Cloud에서 앱 생성
- [ ] Main file 경로 설정: `app/app.py`
- [ ] Deploy!

### Render + Streamlit
- [ ] Render에서 Backend 생성
- [ ] Streamlit에서 Backend URL 설정
- [ ] 둘 다 배포
- [ ] 링크 공유!

## 6. 환경 변수 설정

### Streamlit
```toml
# .streamlit/config.toml
[server]
port = 8501
enableCORS = true

[theme]
primaryColor = "#ff6b6b"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
```

### Render
```bash
# 환경 변수
BACKEND_URL=https://memefusion.onrender.com
PYTHON_VERSION=3.11
```

## 📞 문제 해결

### CORS 에러
백엔드 `backend/main.py`:
```python
allow_origins=["*"]  # 이미 설정됨
```

### 모델 로드 실패
```bash
# render에서 자동 다운로드되도록 설정
# 또는 모델을 버전 관리에 포함
```

### 메모리 부족
- Render 무료 플랜: 512MB
- 실제 서비스는 유료 플랜 사용 권장

