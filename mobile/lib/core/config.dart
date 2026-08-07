class AppConfig {
  // Backend configuration
  static const String backendUrl = 'http://<BACKEND_IP>:8000/api/v1/detect';
  
  // Camera settings
  static const int cameraResolution = 1080;
  
  // Auto capture interval (milliseconds)
  static const int autoCaptureInterval = 500;
  
  // API timeouts
  static const int connectTimeout = 10000;
  static const int receiveTimeout = 10000;
}
