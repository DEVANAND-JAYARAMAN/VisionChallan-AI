import React, { useState, useEffect } from 'react';

interface DetectionCanvasProps {
  imageUrl?: string;
  detections?: any[]; // In a real app, this would be DetectionResult[]
}

const DetectionCanvas: React.FC<DetectionCanvasProps> = ({ imageUrl, detections = [] }) => {
  const [imageLoaded, setImageLoaded] = useState(false);
  
  useEffect(() => {
    if (imageUrl) {
      setImageLoaded(false);
    }
  }, [imageUrl]);

  return (
    <div className="card fade-in">
      <h2 className="section-title">Detection Canvas</h2>

      <div className="canvas-frame">
        {imageUrl ? (
          <>
            <img 
              src={imageUrl} 
              alt="Detection preview" 
              className={`canvas-image ${imageLoaded ? 'is-visible' : 'is-hidden'}`}
              onLoad={() => setImageLoaded(true)}
            />
            {detections.length > 0 && (
              <div className="canvas-overlay">
                {detections.map((detection, index) => (
                  <div
                    key={index}
                    className="canvas-box"
                    style={{
                      left: `${detection.bbox.x}px`,
                      top: `${detection.bbox.y}px`,
                      width: `${detection.bbox.width}px`,
                      height: `${detection.bbox.height}px`,
                    }}
                  >
                    <div className="canvas-label">
                      {detection.label} {Math.round(detection.confidence * 100)}%
                    </div>
                  </div>
                ))}
              </div>
            )}
          </>
        ) : (
          <div className="canvas-empty">
            <p>No image uploaded yet</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default DetectionCanvas;
