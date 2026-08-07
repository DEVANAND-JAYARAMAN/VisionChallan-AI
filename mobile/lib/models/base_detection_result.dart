import 'package:flutter/material.dart';

/// Base class for all detection results
abstract class BaseDetectionResult {
  final String id;
  final String label;
  final double confidence;
  final Rect bbox;
  final DateTime timestamp;

  BaseDetectionResult({
    required this.id,
    required this.label,
    required this.confidence,
    required this.bbox,
    required this.timestamp,
  });

  /// Convert detection result to JSON
  Map<String, dynamic> toJson();

  /// Create detection result from JSON
  factory BaseDetectionResult.fromJson(Map<String, dynamic> json) {
    throw UnimplementedError('Subclasses must implement fromJson');
  }
}

/// Helmet detection result
class HelmetDetectionResult extends BaseDetectionResult {
  HelmetDetectionResult({
    required String id,
    required String label,
    required double confidence,
    required Rect bbox,
    required DateTime timestamp,
  }) : super(
          id: id,
          label: label,
          confidence: confidence,
          bbox: bbox,
          timestamp: timestamp,
        );

  @override
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'label': label,
      'confidence': confidence,
      'bbox': {
        'x': bbox.left,
        'y': bbox.top,
        'width': bbox.width,
        'height': bbox.height,
      },
      'timestamp': timestamp.toIso8601String(),
    };
  }

  static HelmetDetectionResult fromJson(Map<String, dynamic> json) {
    return HelmetDetectionResult(
      id: json['id'],
      label: json['label'],
      confidence: json['confidence'].toDouble(),
      bbox: Rect.fromLTWH(
        json['bbox']['x'].toDouble(),
        json['bbox']['y'].toDouble(),
        json['bbox']['width'].toDouble(),
        json['bbox']['height'].toDouble(),
      ),
      timestamp: DateTime.parse(json['timestamp']),
    );
  }
}

/// Number plate detection result (future expansion)
class NumberPlateDetectionResult extends BaseDetectionResult {
  final String plateNumber;

  NumberPlateDetectionResult({
    required String id,
    required String label,
    required double confidence,
    required Rect bbox,
    required DateTime timestamp,
    required this.plateNumber,
  }) : super(
          id: id,
          label: label,
          confidence: confidence,
          bbox: bbox,
          timestamp: timestamp,
        );

  @override
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'label': label,
      'confidence': confidence,
      'bbox': {
        'x': bbox.left,
        'y': bbox.top,
        'width': bbox.width,
        'height': bbox.height,
      },
      'plateNumber': plateNumber,
      'timestamp': timestamp.toIso8601String(),
    };
  }

  static NumberPlateDetectionResult fromJson(Map<String, dynamic> json) {
    return NumberPlateDetectionResult(
      id: json['id'],
      label: json['label'],
      confidence: json['confidence'].toDouble(),
      bbox: Rect.fromLTWH(
        json['bbox']['x'].toDouble(),
        json['bbox']['y'].toDouble(),
        json['bbox']['width'].toDouble(),
        json['bbox']['height'].toDouble(),
      ),
      timestamp: DateTime.parse(json['timestamp']),
      plateNumber: json['plateNumber'],
    );
  }
}