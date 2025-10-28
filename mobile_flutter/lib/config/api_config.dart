/// API 설정
class ApiConfig {
  // 로컬 개발: 동일 Wi-Fi에서 모바일 접속 가능하도록 로컬 IP 사용
  // 예: http://192.168.0.100:8000
  static const String BASE_URL = 'http://localhost:8000';
  
  // 프로덕션 배포 시:
  // static const String BASE_URL = 'https://your-domain.com';
  
  // API 엔드포인트
  static const String templatesEndpoint = '/templates/';
  static const String swapEndpoint = '/swap/';
  static const String swapVideoEndpoint = '/swap_video/';
  static const String outputsEndpoint = '/outputs/';
  static const String healthEndpoint = '/health';
  
  // 타임아웃 설정 (초)
  static const int connectTimeout = 30;
  static const int receiveTimeout = 300; // 비디오 처리 시간 고려 (5분)
  
  /// 전체 URL 가져오기
  static String get fullUrl => BASE_URL;
  
  /// 템플릿 목록 URL
  static String get templatesUrl => '$BASE_URL$templatesEndpoint';
  
  /// 얼굴 교체 URL
  static String get swapUrl => '$BASE_URL$swapEndpoint';
  
  /// 동영상 얼굴 교체 URL
  static String get swapVideoUrl => '$BASE_URL$swapVideoEndpoint';
  
  /// 결과 파일 URL
  static String outputUrl(String filename) => '$BASE_URL$outputsEndpoint$filename';
}

