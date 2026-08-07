export interface BoundingBox {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
}

export interface DetectionResult {
  class_name: string;
  confidence: number;
  bounding_box: BoundingBox;
}

export interface DetectionResponse {
  detections: DetectionResult[];
  inference_time: number;
  model_name: string;
  total_objects: number;
}

export interface SystemHealth {
  status: string;
}
