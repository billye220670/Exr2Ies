import React from 'react';
import './ConversionStatus.css';

const ConversionStatus = ({ status, message, error }) => {
  if (!status) return null;

  return (
    <div className={`conversion-status ${status}`}>
      {status === 'uploading' && (
        <div className="status-content">
          <div className="spinner"></div>
          <p className="status-message">Uploading file...</p>
        </div>
      )}

      {status === 'converting' && (
        <div className="status-content">
          <div className="spinner"></div>
          <p className="status-message">Converting EXR to IES format...</p>
        </div>
      )}

      {status === 'success' && (
        <div className="status-content">
          <div className="success-icon">✓</div>
          <p className="status-message">{message || 'Conversion completed successfully!'}</p>
        </div>
      )}

      {status === 'error' && (
        <div className="status-content">
          <div className="error-icon">✕</div>
          <div className="error-details">
            <p className="status-message">Conversion failed</p>
            <p className="error-message">{error || 'An unknown error occurred'}</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default ConversionStatus;
