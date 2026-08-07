import 'package:permission_handler/permission_handler.dart';
import 'package:flutter/material.dart';

class PermissionHelper {
  static Future<bool> requestCameraPermission(BuildContext context) async {
    final status = await Permission.camera.request();
    
    if (status == PermissionStatus.granted) {
      return true;
    } else if (status == PermissionStatus.denied) {
      _showPermissionDialog(context, 'Camera permission denied');
    } else if (status == PermissionStatus.permanentlyDenied) {
      _showPermissionDialog(context, 'Camera permission permanently denied. Please enable in settings.');
    }
    
    return false;
  }

  static Future<bool> requestStoragePermission(BuildContext context) async {
    final status = await Permission.storage.request();
    
    if (status == PermissionStatus.granted) {
      return true;
    } else if (status == PermissionStatus.denied) {
      _showPermissionDialog(context, 'Storage permission denied');
    } else if (status == PermissionStatus.permanentlyDenied) {
      _showPermissionDialog(context, 'Storage permission permanently denied. Please enable in settings.');
    }
    
    return false;
  }

  static void _showPermissionDialog(BuildContext context, String message) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: const Text('Permission Required'),
          content: Text(message),
          actions: [
            TextButton(
              onPressed: () {
                Navigator.of(context).pop();
              },
              child: const Text('OK'),
            ),
          ],
        );
      },
    );
  }
}