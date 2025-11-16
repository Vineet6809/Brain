import React, { useState } from 'react';
import axios from 'axios';

const ImageUpload = ({ onUploadSuccess }) => {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState('');
  const [preview, setPreview] = useState(null);

  const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setPreview(URL.createObjectURL(selectedFile));
      setMessage('');
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setMessage('Please select an image first');
      return;
    }

    setUploading(true);
    setMessage('');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post(`${backendUrl}/api/ingest`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      if (response.data.duplicate) {
        setMessage(`⚠️ Duplicate image detected! Already exists as ${response.data.duplicate_of}`);
      } else {
        setMessage(`✅ Image uploaded successfully! ID: ${response.data.id}`);
        if (onUploadSuccess) {
          onUploadSuccess(response.data);
        }
      }

      // Clear form after successful upload
      setFile(null);
      setPreview(null);
    } catch (error) {
      setMessage(`❌ Upload failed: ${error.response?.data?.detail || error.message}`);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="bg-white p-6 rounded-lg shadow-md" data-testid="image-upload-component">
      <h2 className="text-2xl font-bold mb-4 text-gray-800">Upload Image</h2>
      
      <div className="mb-4">
        <label 
          htmlFor="file-input" 
          className="block text-sm font-medium text-gray-700 mb-2"
        >
          Select an image to upload
        </label>
        <input
          id="file-input"
          type="file"
          accept="image/*"
          onChange={handleFileChange}
          className="block w-full text-sm text-gray-500
            file:mr-4 file:py-2 file:px-4
            file:rounded-md file:border-0
            file:text-sm file:font-semibold
            file:bg-blue-50 file:text-blue-700
            hover:file:bg-blue-100
            cursor-pointer"
          data-testid="file-input"
        />
      </div>

      {preview && (
        <div className="mb-4">
          <p className="text-sm font-medium text-gray-700 mb-2">Preview:</p>
          <img 
            src={preview} 
            alt="Preview" 
            className="max-w-xs max-h-64 rounded-md border border-gray-300"
            data-testid="image-preview"
          />
        </div>
      )}

      <button
        onClick={handleUpload}
        disabled={!file || uploading}
        className="w-full bg-blue-600 text-white py-2 px-4 rounded-md
          hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed
          font-semibold transition-colors"
        data-testid="upload-button"
      >
        {uploading ? 'Uploading...' : 'Upload Image'}
      </button>

      {message && (
        <div className={`mt-4 p-3 rounded-md ${
          message.includes('❌') ? 'bg-red-100 text-red-700' :
          message.includes('⚠️') ? 'bg-yellow-100 text-yellow-700' :
          'bg-green-100 text-green-700'
        }`} data-testid="upload-message">
          {message}
        </div>
      )}
    </div>
  );
};

export default ImageUpload;
