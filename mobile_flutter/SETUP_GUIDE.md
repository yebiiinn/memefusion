# Flutter 모바일 앱 설정 가이드

## 📱 Flutter 모바일 앱 빠른 시작

이 프로젝트는 MemeFusion의 Flutter 모바일 앱 클라이언트입니다.

### 1️⃣ Flutter 설치

**macOS (홈브류 사용):**
```bash
brew install --cask flutter
```

**수동 설치:**
- https://flutter.dev/docs/get-started/install/macos
- `flutter doctor` 명령어로 설정 확인

### 2️⃣ Flutter 프로젝트 설정

```bash
cd mobile_flutter
flutter pub get
```

### 3️⃣ 백엔드 서버 주소 설정

`lib/config/api_config.dart` 파일을 열어서:

```dart
// 로컬 개발
static const String BASE_URL = 'http://YOUR_LOCAL_IP:8000';

// 프로덕션
// static const String BASE_URL = 'https://your-domain.com';
```

**로컬 IP 찾기 (macOS):**
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```

### 4️⃣ 백엔드 서버 실행

```bash
# 프로젝트 루트에서
./run_backend.sh
```

### 5️⃣ 앱 실행

**Android 에뮬레이터:**
```bash
cd mobile_flutter
flutter run
```

**iOS 시뮬레이터:**
```bash
cd mobile_flutter
flutter run -d ios
```

**실제 기기:**
- PC와 모바일이 같은 Wi-Fi에 연결되어 있어야 함
- 로컬 IP로 접속 설정

### 6️⃣ 문제 해결

**1. CORS 에러**
- 백엔드 `backend/main.py`에서 CORS 설정 확인
- `allow_origins=["*"]` 확인

**2. 접속 불가**
- 방화벽에서 8000 포트 열기
- PC와 모바일이 같은 네트워크인지 확인

**3. Flutter 버전 충돌**
```bash
flutter clean
flutter pub get
flutter run
```

### 📚 다음 단계

1. API 연동 테스트
2. UI 최적화
3. 로딩 인디케이터 개선
4. 결과 파일 저장 기능 구현

