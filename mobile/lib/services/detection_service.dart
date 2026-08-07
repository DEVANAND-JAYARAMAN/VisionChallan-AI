import 'dart:typed_data';
import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import '../providers/detection_provider.dart';
import '../models/base_detection_result.dart';
import '../core/config.dart';

class DetectionService {
  static const String baseUrl = AppConfig.backendUrl;
  final Dio _dio = Dio();

  DetectionService() {
    // Configure Dio with default settings
    _dio.options.connectTimeout = const Duration(milliseconds: AppConfig.connectTimeout);
    _dio.options.receiveTimeout = const Duration(milliseconds: AppConfig.receiveTimeout);
  }

  Future<DetectionResponse> detectHelmet(Uint8List imageBytes, Function(DetectionResponse) onSuccess) async {
    try {
      final startTime = DateTime.now();
      
      // Create multipart request
      final formData = FormData.fromMap({
        'image': MultipartFile.fromBytes(
          imageBytes,
          filename: 'frame.jpg',
        ),
      });

      // Make POST request to backend
      final response = await _dio.post(
        baseUrl,
        data: formData,
        options: Options(
          contentType: Headers.multipartFormDataContentType,
        ),
      );

      final endTime = DateTime.now();
      final latency = endTime.difference(startTime).inMilliseconds;

      // Parse response
      final responseData = response.data;
      final detections = <BaseDetectionResult>[];
      
      if (responseData['detections'] != null) {
        for (var detectionData in responseData['detections']) {
          final detection = HelmetDetectionResult(
            id: DateTime.now().millisecondsSinceEpoch.toString(),
            label: detectionData['label'],
            confidence: detectionData['confidence'].toDouble(),
            bbox: Rect.fromLTWH(
              detectionData['bbox']['x'].toDouble(),
              detectionData['bbox']['y'].toDouble(),
              detectionData['bbox']['width'].toDouble(),
              detectionData['bbox']['height'].toDouble(),
            ),
            timestamp: DateTime.now(),
          );
          detections.add(detection);
        }
      }

      final detectionResponse = DetectionResponse(
        detections: detections,
        latency: latency,
        rawJson: response.toString(), // For debugging purposes
        imageSize: const Size(1920, 1080), // This should be dynamic based on actual image size
      );

      onSuccess(detectionResponse);
      
      return detectionResponse;
    } on DioException catch (e) {
      // Handle Dio errors
      debugPrint('Dio error: ${e.message}');
      throw Exception('Failed to send image for detection: ${e.message}');
    } catch (e) {
      // Handle other errors
      debugPrint('General error: $e');
      throw Exception('An error occurred during detection: $e');
    }
  }
}
