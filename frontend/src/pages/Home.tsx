import React, { useState, useEffect } from 'react';
import Navbar from '../components/Navbar/Navbar';
import Footer from '../components/Footer/Footer';
import ImageUploader from '../components/ImageUploader/ImageUploader';
import DetectionCanvas from '../components/DetectionCanvas/DetectionCanvas';
import DetectionCard from '../components/DetectionCard/DetectionCard';
import JsonViewer from '../components/JsonViewer/JsonViewer';
import HealthCard from '../components/HealthCard/HealthCard';
import { useDetection } from '../hooks/useDetection';

const Home: React.FC = () => {
  const [theme, setTheme] = useState<'light' | 'dark'>('dark');
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const { detect, fetchSystemHealth, isLoading, detectionResult, systemHealth, error } = useDetection();

  const toggleTheme = () => {
    setTheme(prev => prev === 'dark' ? 'light' : 'dark');
  };

  // Fetch system health on component mount
  useEffect(() => {
    fetchSystemHealth();
  }, [fetchSystemHealth]);

  const handleImageUpload = async (file: File) => {
    const reader = new FileReader();

    reader.onloadend = () => {
      setImagePreview(reader.result as string);
    };

    reader.readAsDataURL(file);
    await detect(file);
  };

  // Determine helmet status based on detection result
  const helmetStatus = detectionResult?.detections.some(d => d.label === 'helmet') ? 'helmet' : 'no_helmet';
  const confidence = detectionResult?.detections.length ? 
    detectionResult.detections.reduce((acc, curr) => acc + curr.confidence, 0) / detectionResult.detections.length : 0;
  const totalObjects = detectionResult?.total_objects || 0;
  const inferenceTime = detectionResult?.inference_time || 0;
  const modelName = detectionResult?.model_name || 'YOLOv8';
  const aiStatus = isLoading ? 'processing' : 'idle';

  return (
    <div className={`app-shell theme-${theme}`}>
      <Navbar theme={theme} toggleTheme={toggleTheme} />
      <main className="dashboard-shell">
        <section className="dashboard-hero card">
          <div>
            <p className="eyebrow">Traffic Safety Intelligence</p>
            <h1 className="hero-title">Helmet detection with live visual feedback</h1>
            <p className="hero-copy">
              Upload an image to send it to the backend, inspect the detections, and review the system health in one place.
            </p>
          </div>

          <div className="hero-status-grid">
            <div>
              <span className="status-label">Backend</span>
              <strong>{systemHealth?.backend || 'unhealthy'}</strong>
            </div>
            <div>
              <span className="status-label">Model</span>
              <strong>{systemHealth?.model_loaded ? 'Loaded' : 'Not loaded'}</strong>
            </div>
            <div>
              <span className="status-label">Runtime</span>
              <strong>{systemHealth?.gpu_cpu || 'CPU'}</strong>
            </div>
          </div>
        </section>

        {error && (
          <section className="alert-card" role="alert">
            <strong>Detection error</strong>
            <span>{error}</span>
          </section>
        )}

        <div className="dashboard-grid">
          <div className="dashboard-column">
            <ImageUploader onImageUpload={handleImageUpload} />

            <DetectionCanvas
              imageUrl={imagePreview || undefined}
              detections={detectionResult?.detections || []}
            />
          </div>

          <div className="dashboard-column">
            <DetectionCard
              helmetStatus={helmetStatus}
              confidence={confidence}
              totalObjects={totalObjects}
              inferenceTime={inferenceTime}
              modelName={modelName}
              aiStatus={aiStatus}
            />

            <JsonViewer data={detectionResult} />

            <HealthCard
              backend={systemHealth?.backend || 'unhealthy'}
              modelLoaded={systemHealth?.model_loaded || false}
              gpuCpu={systemHealth?.gpu_cpu || 'CPU'}
              connectionStatus={systemHealth?.connection_status || 'disconnected'}
            />
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
};

export default Home;