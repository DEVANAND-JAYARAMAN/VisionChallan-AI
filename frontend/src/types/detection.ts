export interface BoundingBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface DetectionResult {
  label: string;
  confidence: number;
  bbox: BoundingBox;
}

export interface DetectionResponse {
  detections: DetectionResult[];
  inference_time: number;
  model_name: string;
  total_objects: number;
}

export interface SystemHealth {
  backend: 'healthy' | 'unhealthy';
  model_loaded: boolean;
  gpu_cpu: string;
  connection_status: 'connected' | 'disconnected';
}