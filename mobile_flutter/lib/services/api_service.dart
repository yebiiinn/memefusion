import 'dart:io';
import 'package:dio/dio.dart';
import 'package:http/http.dart' as http;
import '../config/api_config.dart';
import '../models/api_response.dart';

/// API 통신 서비스
class ApiService {
  final Dio _dio;
  
  ApiService() : _dio = Dio(
    BaseOptions(
      baseUrl: ApiConfig.BASE_URL,
      connectTimeout: Duration(seconds: ApiConfig.connectTimeout),
      receiveTimeout: Duration(seconds: ApiConfig.receiveTimeout),
      headers: {'Content-Type': 'application/json'},
    ),
  );

  /// 템플릿 목록 가져오기
  Future<List<TemplateInfo>> getTemplates() async {
    try {
      final response = await _dio.get(ApiConfig.templatesEndpoint);
      final List<dynamic> data = response.data;
      return data.map((json) => TemplateInfo.fromJson(json)).toList();
    } catch (e) {
      throw Exception('템플릿 목록을 가져오는데 실패했습니다: $e');
    }
  }

  /// 얼굴 교체 (이미지)
  Future<SwapResponse> swapFace({
    required File userImage,
    String userHint = 'funny',
    String templateId = 'auto',
    bool addWatermark = false,
  }) async {
    try {
      final formData = FormData.fromMap({
        'user_image': await MultipartFile.fromFile(
          userImage.path,
          filename: 'face.jpg',
        ),
        'user_hint': userHint,
        'template_id': templateId,
        'add_watermark': addWatermark.toString(),
      });

      final response = await _dio.post(
        ApiConfig.swapEndpoint,
        data: formData,
      );

      return SwapResponse.fromJson(response.data);
    } catch (e) {
      if (e is DioException) {
        throw Exception('얼굴 교체 실패: ${e.response?.data ?? e.message}');
      }
      throw Exception('얼굴 교체 실패: $e');
    }
  }

  /// 얼굴 교체 (동영상)
  Future<VideoSwapResponse> swapVideoFace({
    required File userImage,
    File? videoTemplate,
    String videoTemplateId = 'auto',
    String userHint = 'funny',
  }) async {
    try {
      final formData = FormData.fromMap({
        'user_image': await MultipartFile.fromFile(
          userImage.path,
          filename: 'face.jpg',
        ),
        'video_template_id': videoTemplateId,
        'user_hint': userHint,
        if (videoTemplate != null)
          'video_template': await MultipartFile.fromFile(
            videoTemplate.path,
            filename: 'template.mp4',
          ),
      });

      final response = await _dio.post(
        ApiConfig.swapVideoEndpoint,
        data: formData,
      );

      return VideoSwapResponse.fromJson(response.data);
    } catch (e) {
      if (e is DioException) {
        throw Exception('동영상 얼굴 교체 실패: ${e.response?.data ?? e.message}');
      }
      throw Exception('동영상 얼굴 교체 실패: $e');
    }
  }

  /// 파일 다운로드
  Future<File> downloadFile(String url, String savePath) async {
    try {
      final response = await _dio.download(
        url,
        savePath,
        options: Options(receiveTimeout: Duration(seconds: 300)),
        onReceiveProgress: (received, total) {
          if (total != -1) {
            final progress = (received / total * 100).toStringAsFixed(0);
            print('다운로드 진행: $progress%');
          }
        },
      );
      
      return File(savePath);
    } catch (e) {
      throw Exception('파일 다운로드 실패: $e');
    }
  }

  /// 헬스 체크
  Future<bool> healthCheck() async {
    try {
      final response = await _dio.get(ApiConfig.healthEndpoint);
      return response.data['status'] == 'healthy';
    } catch (e) {
      return false;
    }
  }
}

