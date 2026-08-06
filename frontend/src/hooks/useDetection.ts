import { useState, useCallback } from 'react';
import { detectionApi } from '../services/apiClient';
import { DetectionResponse, SystemHealth } from '../types/detection';

export const useDetection = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [detectionResult, setDetectionResult] = useState<DetectionResponse | null>(null);
  const [systemHealth, setSystemHealth] = useState<SystemHealth | null>(null);
  const [error, setError] = useState<string | null>(null);

  const detect = useCallback(async (imageFile: File) => {
    setIsLoading(true);
    setError(null);
    
    try {
      const result = await detectionApi.detect(imageFile);
      setDetectionResult(result);
    } catch (err) {
      setError('Failed to process image');
      console.error('Detection error:', err);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const fetchSystemHealth = useCallback(async () => {
    try {
      const health = await detectionApi.getHealth();
      setSystemHealth(health);
    } catch (err) {
      console.error('Health check error:', err);
    }
  }, []);

  return {
    detect,
    fetchSystemHealth,
    isLoading,
    detectionResult,
    systemHealth,
    error,
  };
};
