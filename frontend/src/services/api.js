import axios from 'axios';

const API_BASE_URL = '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60 seconds for conversion
});

/**
 * Upload an EXR file and convert it to IES format
 * @param {File} file - The EXR file to upload
 * @returns {Promise} Response with job_id and output_filename
 */
export const uploadFile = async (file) => {
  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  } catch (error) {
    if (error.response) {
      // Server responded with error
      throw new Error(error.response.data.error || 'Upload failed');
    } else if (error.request) {
      // Request made but no response
      throw new Error('No response from server. Please check if the backend is running.');
    } else {
      // Error setting up request
      throw new Error(error.message || 'Failed to upload file');
    }
  }
};

/**
 * Download the converted IES file
 * @param {string} jobId - The job ID from upload response
 * @param {string} filename - The desired filename for download
 * @returns {Promise<Blob>} The IES file as a blob
 */
export const downloadFile = async (jobId, filename) => {
  try {
    const response = await api.get(`/download/${jobId}`, {
      params: { filename },
      responseType: 'blob',
    });
    return response.data;
  } catch (error) {
    if (error.response) {
      // Try to read error message from blob
      const text = await error.response.data.text();
      try {
        const json = JSON.parse(text);
        throw new Error(json.error || 'Download failed');
      } catch {
        throw new Error('Download failed');
      }
    } else {
      throw new Error(error.message || 'Failed to download file');
    }
  }
};

/**
 * Check health of the API
 * @returns {Promise} Health check response
 */
export const healthCheck = async () => {
  try {
    const response = await api.get('/health');
    return response.data;
  } catch (error) {
    throw new Error('Backend server is not responding');
  }
};

export default api;
