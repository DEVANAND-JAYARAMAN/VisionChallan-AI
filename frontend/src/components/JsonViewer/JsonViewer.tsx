import React from 'react';

interface JsonViewerProps {
  data?: any;
}

const JsonViewer: React.FC<JsonViewerProps> = ({ data }) => {
  return (
    <div className="card fade-in">
      <h2 className="section-title">API Response</h2>

      <div className="json-box">
        {data ? (
          <pre className="json-view">
            {JSON.stringify(data, null, 2)}
          </pre>
        ) : (
          <p className="muted-text">No data available</p>
        )}
      </div>
    </div>
  );
};

export default JsonViewer;
