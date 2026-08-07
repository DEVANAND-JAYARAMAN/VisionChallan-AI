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
                      left: `${detection.bounding_box.x1}px`,
                      top: `${detection.bounding_box.y1}px`,
                      width: `${detection.bounding_box.x2 - detection.bounding_box.x1}px`,
                      height: `${detection.bounding_box.y2 - detection.bounding_box.y1}px`,
                    }}
                  >
                    <div className="canvas-label">
                      {detection.class_name} {Math.round(detection.confidence * 100)}%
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
