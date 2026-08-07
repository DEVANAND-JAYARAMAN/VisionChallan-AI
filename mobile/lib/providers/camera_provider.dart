import 'dart:async';
import 'package:flutter/material.dart';
import 'package:camera/camera.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:image_picker/image_picker.dart';
import 'package:path/path.dart' as path;
import 'package:path_provider/path_provider.dart';
import '../services/detection_service.dart';
import 'detection_provider.dart';
import '../core/config.dart';

// Camera controller wrapper
class CameraState {
  final CameraController? cameraController;
  final bool hasCamera;
  final bool isInitializing;
  final bool isAutoCapturing;
  final Timer? autoCaptureTimer;

  CameraState({
    this.cameraController,
    this.hasCamera = false,
    this.isInitializing = false,
    this.isAutoCapturing = false,
    this.autoCaptureTimer,
  });

  CameraState copyWith({
    CameraController? cameraController,
    bool? hasCamera,
    bool? isInitializing,
    bool? isAutoCapturing,
    Timer? autoCaptureTimer,
  }) {
    return CameraState(
      cameraController: cameraController ?? this.cameraController,
      hasCamera: hasCamera ?? this.hasCamera,
      isInitializing: isInitializing ?? this.isInitializing,
      isAutoCapturing: isAutoCapturing ?? this.isAutoCapturing,
      autoCaptureTimer: autoCaptureTimer ?? this.autoCaptureTimer,
    );
  }
}

final cameraProvider = NotifierProvider<CameraNotifier, CameraState>(() => CameraNotifier());

class CameraNotifier extends Notifier<CameraState> {
  late CameraController _controller;
  bool _isInitialized = false;
  bool _isAutoCapturing = false;
  Timer? _autoCaptureTimer;

  @override
  CameraState build() {
    return const CameraState(
      hasCamera: false,
      isInitializing: true,
      isAutoCapturing: false,
    );
  }

  Future<void> initializeCamera() async {
    try {
      final cameras = await availableCameras();
      if (cameras.isNotEmpty) {
        final camera = cameras.first;
        _controller = CameraController(
          camera,
          ResolutionPreset.high,
        );
        
        await _controller.initialize();
        _isInitialized = true;
        
        state = state.copyWith(
          cameraController: _controller,
          hasCamera: true,
          isInitializing: false,
        );
      } else {
        state = state.copyWith(
          hasCamera: false,
          isInitializing: false,
        );
      }
    } catch (e) {
      state = state.copyWith(
        hasCamera: false,
        isInitializing: false,
      );
    }
  }

  Future<void> captureFrame(WidgetRef ref) async {
    if (!_isInitialized || state.cameraController == null) return;
    
    try {
      final image = await _controller.takePicture();
      
      // Get the image bytes
      final bytes = await image.readAsBytes();
      
      // Send to detection service
      final detectionService = DetectionService();
      
      await detectionService.detectHelmet(bytes, (result) {
        // Update detection results through the provider
        ref.read(detectionProvider.notifier).updateResults(result);
      });
    } catch (e) {
      // Handle error
      print('Error capturing frame: $e');
    }
  }

  void toggleAutoCapture(WidgetRef ref) {
    if (_isAutoCapturing) {
      _stopAutoCapture();
    } else {
      _startAutoCapture(ref);
    }
  }

  void _startAutoCapture(WidgetRef ref) {
    _isAutoCapturing = true;
    _autoCaptureTimer = Timer.periodic(Duration(milliseconds: AppConfig.autoCaptureInterval), (timer) {
      captureFrame(ref);
    });
    
    state = state.copyWith(isAutoCapturing: true);
  }

  void _stopAutoCapture() {
    _isAutoCapturing = false;
    _autoCaptureTimer?.cancel();
    _autoCaptureTimer = null;
    
    state = state.copyWith(isAutoCapturing: false);
  }

  @override
  void dispose() {
    _autoCaptureTimer?.cancel();
    _controller.dispose();
    super.dispose();
  }
}
