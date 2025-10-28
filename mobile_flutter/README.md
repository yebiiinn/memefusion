# MemeFusion Mobile (Flutter)

MemeFusion의 모바일 앱 버전입니다. Flutter로 개발되었습니다.

## 🚀 시작하기

### 필수 요구사항
- Flutter SDK 3.0 이상
- Dart 3.0 이상
- Android Studio / Xcode (각 OS별)

### 설치 방법

```bash
# Flutter 프로젝트로 이동
cd mobile_flutter

# 의존성 설치
flutter pub get

# 앱 실행 (디버그 모드)
flutter run

# iOS 시뮬레이터에서 실행
flutter run -d ios

# Android 에뮬레이터에서 실행
flutter run -d android
```

## ⚙️ 설정

### 백엔드 서버 주소 설정

`lib/config/api_config.dart` 파일에서 서버 주소를 설정하세요:

```dart
const String BASE_URL = 'http://YOUR_SERVER_IP:8000';
```

### 로컬 개발 테스트

로컬 개발 시:
1. 백엔드를 실행하세요: `./run_backend.sh`
2. Flutter 앱에서 서버 주소를 로컬 IP로 설정하세요
3. 모바일과 PC가 같은 Wi-Fi에 연결되어 있어야 합니다

## 📱 기능

### 이미지 얼굴 교체
- 갤러리에서 얼굴 사진 선택
- 밈 템플릿 선택 (자동 선택 가능)
- 결과 이미지 저장 및 공유

### 동영상 얼굴 교체
- 갤러리에서 동영상 템플릿 선택
- 얼굴 이미지 선택
- 결과 동영상 저장 및 공유

## 🏗️ 프로젝트 구조

```
lib/
├── config/
│   └── api_config.dart       # API 설정
├── models/
│   └── api_response.dart     # API 응답 모델
├── services/
│   └── api_service.dart      # API 통신 서비스
├── screens/
│   ├── home_screen.dart      # 메인 화면
│   ├── image_swap_screen.dart
│   └── video_swap_screen.dart
├── widgets/
│   ├── upload_button.dart
│   └── progress_indicator.dart
└── main.dart                 # 앱 진입점
```

## 📦 주요 패키지

- `http`: HTTP 통신
- `image_picker`: 이미지/동영상 선택
- `image_gallery_saver`: 결과 파일 저장
- `share_plus`: 결과 공유
- `dio`: 파일 업로드 (MultipartFormData)

## 🎨 UI/UX

- Material Design 3
- 다크 모드 지원
- 로딩 애니메이션 및 진행률 표시
- 사용자 친화적인 에러 메시지

## 🔒 권한

- **Android**: `android/app/src/main/AndroidManifest.xml`
  - `INTERNET`
  - `READ_EXTERNAL_STORAGE`
  - `WRITE_EXTERNAL_STORAGE`
  - `CAMERA`

- **iOS**: `ios/Runner/Info.plist`
  - `NSPhotoLibraryUsageDescription`
  - `NSCameraUsageDescription`

## 📝 개발 일정

- [x] 프로젝트 구조 생성
- [ ] API 연동 (이미지 얼굴 교체)
- [ ] API 연동 (동영상 얼굴 교체)
- [ ] UI 구현
- [ ] 테스트
- [ ] 배포 준비

