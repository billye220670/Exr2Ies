import React from 'react';
import './DownloadButton.css';

const DownloadButton = ({ jobId, filename, onDownload }) => {
  const handleDownload = async () => {
    try {
      await onDownload(jobId, filename);
    } catch (error) {
      alert(`Download failed: ${error.message}`);
    }
  };

  if (!jobId) return null;

  return (
    <div className="download-container">
      <button className="download-button" onClick={handleDownload}>
        <span className="download-icon">⬇</span>
        Download IES File
      </button>
    </div>
  );
};

export default DownloadButton;
