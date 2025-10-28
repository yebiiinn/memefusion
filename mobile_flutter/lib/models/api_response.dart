/// API 응답 모델

/// 템플릿 정보
class TemplateInfo {
  final String id;
  final String name;
  final String description;
  final String path;
  final bool exists;

  TemplateInfo({
    required this.id,
    required this.name,
    required this.description,
    required this.path,
    required this.exists,
  });

  factory TemplateInfo.fromJson(Map<String, dynamic> json) {
    return TemplateInfo(
      id: json['id'] as String,
      name: json['name'] as String,
      description: json['description'] as String,
      path: json['path'] as String,
      exists: json['exists'] as bool,
    );
  }
}

/// 얼굴 교체 응답
class SwapResponse {
  final bool success;
  final String resultPath;
  final String templateId;
  final String message;

  SwapResponse({
    required this.success,
    required this.resultPath,
    required this.templateId,
    required this.message,
  });

  factory SwapResponse.fromJson(Map<String, dynamic> json) {
    return SwapResponse(
      success: json['success'] as bool,
      resultPath: json['result_path'] as String,
      templateId: json['template_id'] as String,
      message: json['message'] as String,
    );
  }
}

/// 동영상 얼굴 교체 응답
class VideoSwapResponse {
  final bool success;
  final String? outputPath;
  final int totalFrames;
  final int processedFrames;
  final double duration;
  final double fps;
  final String resolution;
  final bool hasAudio;
  final String? error;

  VideoSwapResponse({
    required this.success,
    this.outputPath,
    required this.totalFrames,
    required this.processedFrames,
    required this.duration,
    required this.fps,
    required this.resolution,
    required this.hasAudio,
    this.error,
  });

  factory VideoSwapResponse.fromJson(Map<String, dynamic> json) {
    return VideoSwapResponse(
      success: json['success'] as bool,
      outputPath: json['output_path'] as String?,
      totalFrames: json['total_frames'] as int? ?? 0,
      processedFrames: json['processed_frames'] as int? ?? 0,
      duration: (json['duration'] as num?)?.toDouble() ?? 0.0,
      fps: (json['fps'] as num?)?.toDouble() ?? 0.0,
      resolution: json['resolution'] as String? ?? '',
      hasAudio: json['has_audio'] as bool? ?? false,
      error: json['error'] as String?,
    );
  }
}

/// API 에러
class ApiError {
  final String message;
  final String? detail;

  ApiError({required this.message, this.detail});

  factory ApiError.fromJson(Map<String, dynamic> json) {
    return ApiError(
      message: json['message'] as String? ?? '알 수 없는 오류',
      detail: json['detail'] as String?,
    );
  }
}

