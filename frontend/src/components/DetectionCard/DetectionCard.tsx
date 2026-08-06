import React from 'react';

interface DetectionCardProps {
  helmetStatus?: 'helmet' | 'no_helmet';
  confidence?: number;
  totalObjects?: number;
  inferenceTime?: number;
  modelName?: string;
  aiStatus?: 'processing' | 'idle' | 'error';
}

const DetectionCard: React.FC<DetectionCardProps> = ({
  helmetStatus = 'no_helmet',
  confidence = 0,
  totalObjects = 0,
  inferenceTime = 0,
  modelName = 'YOLOv8',
  aiStatus = 'idle'
}) => {
  return (
    <div className="card fade-in">
      <h2 className="section-title">Detection Summary</h2>

      <div className="metric-grid">
        <div className="metric-row">
          <span>Helmet Status</span>
          <strong className={helmetStatus === 'helmet' ? 'text-success' : 'text-danger'}>
            {helmetStatus === 'helmet' ? 'Wearing Helmet' : 'No Helmet'}
          </strong>
        </div>

        <div className="metric-row">
          <span>Confidence</span>
          <strong>{Math.round(confidence * 100)}%</strong>
        </div>

        <div className="metric-row">
          <span>Total Objects</span>
          <strong>{totalObjects}</strong>
        </div>

        <div className="metric-row">
          <span>Inference Time</span>
          <strong>{inferenceTime.toFixed(2)}ms</strong>
        </div>

        <div className="metric-row">
          <span>Model Name</span>
          <strong>{modelName}</strong>
        </div>

        <div className="metric-row">
          <span>AI Status</span>
          <strong className={
            aiStatus === 'processing' ? 'text-warning' :
            aiStatus === 'error' ? 'text-danger' : 'text-success'
          }>
            {aiStatus.charAt(0).toUpperCase() + aiStatus.slice(1)}
          </strong>
        </div>
      </div>
    </div>
  );
};

export default DetectionCard;
