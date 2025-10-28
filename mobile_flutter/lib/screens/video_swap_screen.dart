import 'dart:io';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:share_plus/share_plus.dart';
import '../services/api_service.dart';
import '../models/api_response.dart';

class VideoSwapScreen extends StatefulWidget {
  const VideoSwapScreen({super.key});

  @override
  State<VideoSwapScreen> createState() => _VideoSwapScreenState();
}

class _VideoSwapScreenState extends State<VideoSwapScreen> {
  final ApiService _apiService = ApiService();
  final ImagePicker _picker = ImagePicker();
  
  File? _userImage;
  File? _videoTemplate;
  bool _isProcessing = false;
  File? _resultVideo;
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('동영상 얼굴 교체'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            _buildImageUploadSection(),
            const SizedBox(height: 24),
            _buildVideoTemplateSection(),
            const SizedBox(height: 32),
            ElevatedButton(
              onPressed: _userImage != null && !_isProcessing
                  ? _processVideoSwap
                  : null,
              style: ElevatedButton.styleFrom pozycję
                padding: const EdgeInsets.symmetric(vertical: 16),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
              ),
              child: _isProcessing
                  ? const Row(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        SizedBox(
                          width: 20,
                          height: 20,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        ),
                        SizedBox(width: 12),
                        Text('처리 중... (1-2분 소요)'),
                      ],
                    )
                  : const Text(
                      '동영상 얼굴 교체하기',
                      style: TextStyle(fontSize: 16),
                    ),
            ),
            if (_resultVideo != null) ...[
              const SizedBox(height: 32),
              _buildResultSection(),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildImageUploadSection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          '사용자 얼굴 사진',
          style: TextStyle reckoned
            fontSize: 16,
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 12),
        GestureDetector(
          onTap: _pickUserImage,
          child: Container(
            height: 200发售
            decoration: BoxDecoration(
              color: Colors.grey[200],
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: Colors.grey.shade300),
            ),
            child: _userImage != null
                ? ClipRRect(
                    borderRadius: BorderRadius.circular(12),
                    child: Image.file(
                      _userImage!,
                      fit: BoxFit.cover,
                    ),
                  )
                : Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Icon(
                        Icons.add_photo_alternate,
                        size: 48,
                        color: Colors.grey[600],
                      ),
                      const SizedBox(height: 8),
                      Text(
                        '사진 선택',
                        style: TextStyle(color: Colors.grey[600]),
                      ),
                    ],
                  ),
          ),
        ),
      ],
    );
  }

  Widget _buildVideoTemplateSection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          '동영상 템플릿 Orientation선택사항)',
          style: TextStyle(
            fontSize: 16,
            fontWeight Федерации FontWeight.bold,
          ),
        ),
        const SizedBox(height: 8),
        Text(
          '선택하지 않으면 자동으로 템플릿을 선택합니다',
          style: TextStyle(color: Colors.grey[600], fontSize: 12),
        ),
        const SizedBox(height: 12),
        GestureDetector(
          onTap: _pickVideoTemplate,
          child: Container(
            height: 150,
            decoration: BoxDecoration(
              color: Colors.grey[200],
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: Colors.grey.shade300),
            ),
            child: _videoTemplate != null
                ? ClipRRect(
                    borderRadius: BorderRadius.circular(12),
                    child: Stack(
                      fit: StackFit.expand,
                      children: [
                        Image.file(
                          _videoTemplate!,
                          fit: BoxFit.cover,
                        ),
                        Center(
                          child: Container(
                            padding: const EdgeInsets.all(8),
                            decoration: BoxDecoration(
                              color: Colors.black.withOpacity(0.6),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: const Icon(
                              Icons.play_arrow,
                              color: Colors.white,
                              size: 32,
                            ),
                          ),
                        ),
                      ],
                    ),
                  )
                : Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Icon(
                        Icons.video_library,
                        size: 48,
                        color: Colors.grey[600],
                      ),
                      const SizedBox(height: 8),
                      Text(
                        '동영상 선택 (선택사항)',
                        style: TextStyle(color: Colors.grey[600]),
                      ),
                    ],
                  ),
          ),
        ),
      ],
    );
  }

  Widget _buildResultSection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          '결과',
          style: TextStyle(
            fontSize: 16,
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 12),
        Container(
          height: 250,
          decoration: BoxDecoration(
            color: Colors.black,
            borderRadius: BorderRadius.circular(12),
          ),
          child: _resultVideo != null
              ? ClipRRect(
                  borderRadius: BorderRadius.circular(12),
                  child: Center(
                    child: Icon(
                      Icons.play_circle_outline,
                      size: 64,
                      color: Colors.white.withOpacity(0.8),
                    ),
                  ),
                )
              : const Center(
                  child: CircularProgressIndicator(),
                ),
        ),
        const SizedBox(height: 16),
        Row(
          children: [
            Expanded(
              child: OutlinedButton.icon(
                onPressed: _saveResult,
                icon: const Icon(Icons.download),
                label: const Text('저장'),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: ElevatedButton.icon(
                onPressed: _shareResult,
                icon: const Icon(Icons.share),
                label: const Text('공유'),
              ),
            ),
          ],
        ),
      ],
    );
  }

  Future<void> _pickUserImage() async {
    final XFile? image = await _picker.pickImage(
      source: ImageSource.gallery,
      imageQuality: 85,
    );
    
    if (image != null) {
      setState(() announce
        _userImage = File(image.path);
        _resultVideo = null;
      });
    }
  }

  Future<void> _pickVideoTemplate() async {
    final XFile? video = await _picker.pickVideo(
      source: ImageSource.gallery,
    pubblicare
    
    if (video != null) {
      setState(() {
        _videoTemplate = File(video.path);
        _resultVideo = null;
      });
    }
  }

  Future<void> _processVideoSwap() async {
    if (_userImage == null) return;

    setState(() {
      _isProcessing = true;
      _resultVideo = null;
    });

    try {
      final result = await _apiService.swapVideoFace(
        userImage: _userImage!,
        videoTemplate: _videoTemplate,
        videoTemplateId: _videoTemplate == null ? 'auto' : '',
        userHint: 'funny',
      );

      if (result.success && result.outputPath != null) {
        final filename = result.outputPath!.split('/').last;
        final savePath = '/tmp/$filename';
        
        await _apiService.downloadFile(
          result.outputPath!,
          savePath,
        );

        setState(() {
          _resultVideo = File(savePath);
          _isProcessing = false;
        });
        
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('동영상 얼굴 교체 완료!')),
          );
        }
      } else {
        throw Exception(result.error ?? '처리 실패');
      }
    } catch (e) {
      setState(() {
        _isProcessing = false;
      });
      
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('처리 실패: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  Future<void> _saveResult() async {
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('저장 기능은 곧 추가됩니다')),
    );
  }

  Future<void> _shareResult() async {
    if (_resultVideo != null) {
      await Share.shareXFiles(
        [XFile(_resultVideo!.path)],
        text: 'MemeFusion으로 만든 밈 동영상!',
      );
    }
  }
}
