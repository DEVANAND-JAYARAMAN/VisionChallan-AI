import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../models/base_detection_result.dart';

// Detection state
class DetectionState {
  final List<BaseDetectionResult> detections;
  final int helmetCount;
  final int noHelmetCount;
  final int totalDetections;
  final int? latency;
  final String? rawJson;
  final bool hasResults;
  final Size imageSize;
  final bool isAutoCapturing;

  DetectionState({
    this.detections = const [],
    this.helmetCount = 0,
    this.noHelmetCount = 0,
    this.totalDetections = 0,
    this.latency,
    this.rawJson,
    this.hasResults = false,
    this.imageSize = const Size(0, 0),
    this.isAutoCapturing = false,
  });

  DetectionState copyWith({
    List<BaseDetectionResult>? detections,
    int? helmetCount,
    int? noHelmetCount,
    int? totalDetections,
    int? latency,
    String? rawJson,
    bool? hasResults,
    Size? imageSize,
    bool? isAutoCapturing,
  }) {
    return DetectionState(
      detections: detections ?? this.detections,
      helmetCount: helmetCount ?? this.helmetCount,
      noHelmetCount: noHelmetCount ?? this.noHelmetCount,
      totalDetections: totalDetections ?? this.totalDetections,
      latency: latency ?? this.latency,
      rawJson: rawJson ?? this.rawJson,
      hasResults: hasResults ?? this.hasResults,
      imageSize: imageSize ?? this.imageSize,
      isAutoCapturing: isAutoCapturing ?? this.isAutoCapturing,
    );
  }
}

final detectionProvider = NotifierProvider<DetectionNotifier, DetectionState>(() => DetectionNotifier());

class DetectionNotifier extends Notifier<DetectionState> {
  @override
  DetectionState build() {
    return const DetectionState();
  }

  void updateResults(DetectionResponse response) {
    // Calculate counts
    int helmetCount = 0;
    int noHelmetCount = 0;
    
    for (var detection in response.detections) {
      if (detection.label == 'helmet') {
        helmetCount++;
      } else if (detection.label == 'no_helmet') {
        noHelmetCount++;
      }
    }

    state = state.copyWith(
      detections: response.detections,
      helmetCount: helmetCount,
      noHelmetCount: noHelmetCount,
      totalDetections: response.detections.length,
      latency: response.latency,
      rawJson: response.rawJson,
      hasResults: true,
      imageSize: response.imageSize,
    );
  }

  void setIsAutoCapturing(bool value) {
    state = state.copyWith(isAutoCapturing: value);
  }
}

// Response model for detection
class DetectionResponse {
  final List<BaseDetectionResult> detections;
  final int? latency;
  final String? rawJson;
  final Size imageSize;

  DetectionResponse({
    required this.detections,
    this.latency,
    this.rawJson,
    required this.imageSize,
  });
}
