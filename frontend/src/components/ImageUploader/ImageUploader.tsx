import React, { useState, useRef } from 'react';

interface ImageUploaderProps {
  onImageUpload?: (file: File) => void;
}

const ImageUploader: React.FC<ImageUploaderProps> = ({ onImageUpload }) => {
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setImagePreview(reader.result as string);
        if (onImageUpload) {
          onImageUpload(file);
        }
      };
      reader.readAsDataURL(file);
    }
  };

  const triggerFileInput = () => {
    fileInputRef.current?.click();
  };

  const handleCameraClick = () => {
    // In a real app, this would open the camera
    alert('Camera functionality would open here');
  };

  return (
    <div className="card fade-in">
      <h2 className="section-title">Image Processing</h2>

      <div className="uploader-layout">
        <div
          className="uploader-dropzone"
          onClick={triggerFileInput}
        >
          <span className="uploader-icon">📁</span>
          <p>
            <strong>Click to upload</strong> or drag and drop
          </p>
          <span className="uploader-caption">PNG, JPG, GIF up to 10MB</span>
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleImageUpload}
            accept="image/*"
            className="hidden-input"
          />
        </div>

        <div className="uploader-actions">
          <button
            onClick={triggerFileInput}
            className="btn-primary"
          >
            Upload Image
          </button>
          <button
            onClick={handleCameraClick}
            className="btn-secondary"
          >
            Open Camera
          </button>
        </div>
      </div>
      
      {imagePreview && (
        <div className="preview-block">
          <h3 className="preview-title">Preview</h3>
          <img
            src={imagePreview}
            alt="Preview"
            className="preview-image"
          />
        </div>
      )}
    </div>
  );
};

export default ImageUploader;
