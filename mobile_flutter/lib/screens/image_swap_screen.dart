import 'dart:io';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:share_plus/share_plus.dart';
import '../services/api_service.dart';
import '../models/api_response.dart';
import '../widgets/loading_overlay.dart';

class ImageSwapScreen extends StatefulWidget {
  const ImageSwapScreen({super.key});

  @override
  State<ImageSwapScreen> createState() => _ImageSwapScreenState();
}

class _ImageSwapScreenState extends State<ImageSwapScreen> {
  final ApiService _apiService = ApiService();
  final ImagePicker _picker = ImagePicker();
  
  File? _userImage;
  bool _isProcessing = false;
  File? _resultImage;
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('이미지 얼굴 교체'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // 사용자 이미지 업로드
            _buildImageUploadSection(),
            
            const SizedBox(height: 32),
            
            // 처리 버튼
            ElevatedButton(
              onPressed: _userImage != null && !_isProcessing
                  ? _processImageSwap
                  : null,
              style: ElevatedButton.styleFrom(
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
                        Text('처리 중...'),
                      ],
                    )
                  : const Text(
                      '얼굴 교체하기',
                      style: TextStyle(fontSize: 16),
                    ),
            ),
            
            if (_resultImage != null) ...[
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
          style: TextStyle(
            fontSize: 16,
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 12),
        GestureDetector(
          onTap: _pickUserImage,
          child: Container(
            height: 200,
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
        ClipRRect(
          borderRadius: BorderRadius.circular(12),
          child: Image.file(_resultImage!),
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
      setState(() {
        _userImage = File(image.path);
        _resultImage = null;
      });
    }
  }

  Future<void> _processImageSwap() async {
    if (_userImage == null) return;

    setState(() {
      _isProcessing = true;
      _resultImage = null;
    });

    try {
      final result = await _apiService.swapFace(
        userImage: _userImage!,
        userHint: 'funny',
        templateId: 'auto',
      );

      if (result.success) {
        // 결과 이미지 다운로드
        final prevFilename = result.resultPath.split('/').last;
        final savePath = '/tmp/$prevFilename';
        
        await _apiService.downloadFile(
          result.resultPath,
          savePath,
        );

        setState(() {
          _resultImage = File(savePath);
          _isProcessing = false;
        });
        
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('얼굴 교체 완료!')),
          );
        }
      } else {
        throw Exception(result.message);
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
    // TODO: 앨범에 저장 구현
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('저장 기능은 곧 추가됩니다')),
    );
  }

  Future<void> _shareResult() async {
    if (_resultImage != null) {
      await Share.shareXFiles(
        [XFile(_resultImage!.path)],
        text: 'MemeFusion으로 만든 밈!',
      );
    }
  }
}

