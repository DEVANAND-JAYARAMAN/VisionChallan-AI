import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:camera/camera.dart';
import 'package:permission_handler/permission_handler.dart';
import '../widgets/custom_button.dart';
import '../providers/camera_provider.dart';
import '../providers/detection_provider.dart';

class HomeScreen extends ConsumerWidget {
  const HomeScreen({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final cameraProvider = ref.watch(cameraProvider);
    final detectionProvider = ref.watch(detectionProvider);

    // Initialize camera when screen is loaded
    WidgetsBinding.instance.addPostFrameCallback((_) {
      ref.read(cameraProvider.notifier).initializeCamera();
    });

    return Scaffold(
      appBar: AppBar(
        title: const Text('VisionChallan AI'),
        centerTitle: true,
        actions: [
          IconButton(
            icon: const Icon(Icons.settings),
            onPressed: () {},
          ),
        ],
      ),
      body: Column(
        children: [
          // Camera Preview Area
          Expanded(
            child: Stack(
              children: [
                // Camera Preview
                if (cameraProvider.hasCamera && !cameraProvider.isInitializing)
                  CameraPreview(cameraProvider.cameraController!)
                else if (cameraProvider.isInitializing)
                  const Center(child: CircularProgressIndicator())
                else
                  const Center(
                    child: Text(
                      'Camera not available',
                      style: TextStyle(color: Colors.white),
                    ),
                  ),
                
                // Overlay for detection results
                if (detectionProvider.hasResults)
                  Positioned.fill(
                    child: GestureDetector(
                      onTap: () {
                        // Handle tap to focus if needed
                      },
                      child: Container(
                        color: Colors.transparent,
                        child: CustomPaint(
                          painter: DetectionOverlayPainter(
                            detections: detectionProvider.detections,
                            imageSize: detectionProvider.imageSize,
                          ),
                        ),
                      ),
                    ),
                  ),
              ],
            ),
          ),
          
          // Controls Section
          Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              children: [
                // Detection Info
                if (detectionProvider.hasResults)
                  Container(
                    padding: const EdgeInsets.all(12),
                    margin: const EdgeInsets.only(bottom: 16),
                    decoration: BoxDecoration(
                      color: const Color(0xFF1E1E1E),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                      children: [
                        Column(
                          children: [
                            Text(
                              '${detectionProvider.helmetCount}',
                              style: const TextStyle(
                                fontSize: 24,
                                fontWeight: FontWeight.bold,
                                color: Colors.green,
                              ),
                            ),
                            const Text(
                              'With Helmet',
                              style: TextStyle(color: Colors.grey),
                            ),
                          ],
                        ),
                        Column(
                          children: [
                            Text(
                              '${detectionProvider.noHelmetCount}',
                              style: const TextStyle(
                                fontSize: 24,
                                fontWeight: FontWeight.bold,
                                color: Colors.red,
                              ),
                            ),
                            const Text(
                              'Without Helmet',
                              style: TextStyle(color: Colors.grey),
                            ),
                          ],
                        ),
                        Column(
                          children: [
                            Text(
                              '${detectionProvider.totalDetections}',
                              style: const TextStyle(
                                fontSize: 24,
                                fontWeight: FontWeight.bold,
                                color: Colors.white,
                              ),
                            ),
                            const Text(
                              'Total',
                              style: TextStyle(color: Colors.grey),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                
                // Latency Info
                if (detectionProvider.latency != null)
                  Container(
                    padding: const EdgeInsets.all(12),
                    margin: const EdgeInsets.only(bottom: 16),
                    decoration: BoxDecoration(
                      color: const Color(0xFF1E1E1E),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        const Icon(
                          Icons.timer,
                          color: Colors.blue,
                          size: 20,
                        ),
                        const SizedBox(width: 8),
                        Text(
                          '${detectionProvider.latency}ms',
                          style: const TextStyle(
                            fontSize: 16,
                            fontWeight: FontWeight.bold,
                            color: Colors.blue,
                          ),
                        ),
                      ],
                    ),
                  ),
                
                // Action Buttons
                Row(
                  children: [
                    Expanded(
                      child: CustomButton(
                        text: 'Capture Frame',
                        onPressed: () {
                          ref.read(cameraProvider.notifier).captureFrame(ref);
                        },
                      ),
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: CustomButton(
                        text: 'Auto Capture',
                        onPressed: () {
                          ref.read(cameraProvider.notifier).toggleAutoCapture(ref);
                        },
                        backgroundColor: detectionProvider.isAutoCapturing 
                            ? const Color(0xFFD50000) 
                            : const Color(0xFF00C853),
                      ),
                    ),
                  ],
                ),
                
                const SizedBox(height: 16),
                
                // Expandable JSON Panel
                if (detectionProvider.rawJson != null)
                  Container(
                    margin: const EdgeInsets.only(top: 8),
                    decoration: BoxDecoration(
                      color: const Color(0xFF1E1E1E),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: ExpansionTile(
                      title: const Text(
                        'Raw Detection Data',
                        style: TextStyle(color: Colors.white),
                      ),
                      children: [
                        Container(
                          padding: const EdgeInsets.all(12),
                          child: SingleChildScrollView(
                            child: Text(
                              detectionProvider.rawJson!,
                              style: const TextStyle(
                                fontFamily: 'monospace',
                                fontSize: 12,
                                color: Colors.white,
                              ),
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class DetectionOverlayPainter extends CustomPainter {
  final List<BaseDetectionResult> detections;
  final Size imageSize;

  DetectionOverlayPainter({
    required this.detections,
    required this.imageSize,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.0;

    for (var detection in detections) {
      final rect = Rect.fromLTWH(
        detection.bbox.x * size.width,
        detection.bbox.y * size.height,
        detection.bbox.width * size.width,
        detection.bbox.height * size.height,
      );

      if (detection.label == 'helmet') {
        paint.color = Colors.green;
      } else {
        paint.color = Colors.red;
      }

      canvas.drawRect(rect, paint);

      // Draw label and confidence
      final labelPaint = Paint()
        ..color = Colors.white
        ..style = PaintingStyle.fill
        ..fontSize = 14;

      final text = '${detection.label} (${(detection.confidence * 100).toStringAsFixed(1)}%)';
      final textPainter = TextPainter(
        text: TextSpan(text: text, style: const TextStyle(color: Colors.white)),
        textDirection: TextDirection.ltr,
      )..layout();

      canvas.drawParagraph(
        textPainter.paragraph,
        Offset(rect.left, rect.top - 20),
      );
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) {
    return true;
  }
}
