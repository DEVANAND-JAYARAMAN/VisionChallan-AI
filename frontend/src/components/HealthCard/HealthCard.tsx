import React from 'react';

interface HealthCardProps {
  backend?: 'healthy' | 'unhealthy';
  modelLoaded?: boolean;
  gpuCpu?: string;
  connectionStatus?: 'connected' | 'disconnected';
}

const HealthCard: React.FC<HealthCardProps> = ({
  backend = 'unhealthy',
  modelLoaded = false,
  gpuCpu = 'CPU',
  connectionStatus = 'disconnected'
}) => {
  const backendStatus = backend === 'healthy' ? 'Healthy' : 'Unhealthy';

  return (
    <div className="card fade-in">
      <h2 className="section-title">System Health</h2>

      <div className="health-stack">
        <div className="health-row">
          <div className="health-row__label">
            <span className={`health-dot ${connectionStatus === 'connected' ? 'is-green' : 'is-red'}`} />
            <span>Backend</span>
          </div>
          <span className={`health-pill ${connectionStatus === 'connected' ? 'is-green' : 'is-red'}`}>
            {connectionStatus === 'connected' ? 'Connected' : 'Disconnected'}
          </span>
        </div>

        <div className="health-row">
          <div className="health-row__label">
            <span className="health-dot is-cyan" />
            <span>Model Loaded</span>
          </div>
          <span className={`health-pill ${modelLoaded ? 'is-green' : 'is-red'}`}>
            {modelLoaded ? 'Yes' : 'No'}
          </span>
        </div>

        <div className="health-row">
          <div className="health-row__label">
            <span className="health-dot is-purple" />
            <span>GPU/CPU</span>
          </div>
          <span className="health-pill is-neutral">
            {gpuCpu}
          </span>
        </div>

        <div className="health-row">
          <div className="health-row__label">
            <span className={`health-dot ${backend === 'healthy' ? 'is-green' : 'is-red'}`} />
            <span>Backend Status</span>
          </div>
          <span className={`health-pill ${backend === 'healthy' ? 'is-green' : 'is-red'}`}>
            {backendStatus}
          </span>
        </div>
      </div>
    </div>
  );
};

export default HealthCard;
