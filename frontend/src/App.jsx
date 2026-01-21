import React, { useState } from 'react';
import FileUpload from './components/FileUpload';
import ConversionStatus from './components/ConversionStatus';
import DownloadButton from './components/DownloadButton';
import { uploadFile, downloadFile } from './services/api';
import './App.css';

function App() {
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState(null); // null, 'uploading', 'converting', 'success', 'error'
  const [jobId, setJobId] = useState(null);
  const [outputFilename, setOutputFilename] = useState(null);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState(null);

  const handleFileSelect = async (selectedFile) => {
    setFile(selectedFile);
    setStatus('uploading');
    setError(null);
    setJobId(null);
    setOutputFilename(null);

    try {
      // Upload and convert
      setStatus('converting');
      const response = await uploadFile(selectedFile);

      // Success
      setStatus('success');
      setJobId(response.job_id);
      setOutputFilename(response.output_filename);
      setMessage(response.message);
    } catch (err) {
      // Error
      setStatus('error');
      setError(err.message);
      console.error('Conversion error:', err);
    }
  };

  const handleDownload = async (jobId, filename) => {
    try {
      // Download the file
      const blob = await downloadFile(jobId, filename);

      // Create download link
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();

      // Cleanup
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      throw err;
    }
  };

  const handleReset = () => {
    setFile(null);
    setStatus(null);
    setJobId(null);
    setOutputFilename(null);
    setError(null);
    setMessage(null);
  };

  return (
    <div className="app">
      <div className="app-container">
        <header className="app-header">
          <h1 className="app-title">EXR to IES Converter</h1>
          <p className="app-subtitle">
            Convert OpenEXR light maps to IES photometric data files
          </p>
        </header>

        <main className="app-main">
          <FileUpload
            onFileSelect={handleFileSelect}
            disabled={status === 'uploading' || status === 'converting'}
          />

          <ConversionStatus status={status} message={message} error={error} />

          <DownloadButton
            jobId={jobId}
            filename={outputFilename}
            onDownload={handleDownload}
          />

          {(status === 'success' || status === 'error') && (
            <div className="reset-container">
              <button className="reset-button" onClick={handleReset}>
                Convert Another File
              </button>
            </div>
          )}
        </main>

        <footer className="app-footer">
          <p>Supports EXR files up to 100MB</p>
          <p>Generates IESNA LM-63-2002 format files</p>
        </footer>
      </div>
    </div>
  );
}

export default App;
