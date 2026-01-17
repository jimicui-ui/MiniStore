import React, { useState } from 'react';
import { productService } from '../../services/products';
import { useToast } from '../../context/ToastContext';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import './ProductImageUpload.css';

const ProductImageUpload = ({ productId, currentImageUrl, onImageUploaded }) => {
  const { showSuccess, showError } = useToast();
  const [uploading, setUploading] = useState(false);
  const [preview, setPreview] = useState(null);
  const [file, setFile] = useState(null);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (!selectedFile) return;

    // Validate file type
    const allowedTypes = ['image/jpeg', 'image/png', 'image/webp'];
    if (!allowedTypes.includes(selectedFile.type)) {
      showError('Please select a JPEG, PNG, or WebP image');
      return;
    }

    // Validate file size (2MB for products)
    const maxSize = 2 * 1024 * 1024; // 2MB
    if (selectedFile.size > maxSize) {
      showError('Image size must be less than 2MB');
      return;
    }

    setFile(selectedFile);

    // Create preview
    const reader = new FileReader();
    reader.onloadend = () => {
      setPreview(reader.result);
    };
    reader.readAsDataURL(selectedFile);
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    try {
      const result = await productService.uploadProductImage(productId, file);
      showSuccess('Image uploaded successfully');
      if (onImageUploaded) {
        onImageUploaded(result.image_url || preview);
      }
      setFile(null);
      setPreview(null);
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        'Failed to upload image';
      showError(errorMessage);
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm('Are you sure you want to delete this image?')) {
      return;
    }

    setUploading(true);
    try {
      await productService.deleteProductImage(productId);
      showSuccess('Image deleted successfully');
      if (onImageUploaded) {
        onImageUploaded(null);
      }
      setPreview(null);
      setFile(null);
    } catch (error) {
      showError('Failed to delete image');
    } finally {
      setUploading(false);
    }
  };

  const displayImage = preview || currentImageUrl;

  return (
    <div className="product-image-upload">
      <label className="upload-label">Product Image</label>
      <div className="image-upload-area">
        {displayImage ? (
          <div className="image-preview-container">
            <img src={displayImage} alt="Product preview" className="image-preview" />
            <div className="image-actions">
              <label className="btn btn-outline btn-small">
                Change Image
                <input
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  onChange={handleFileChange}
                  style={{ display: 'none' }}
                />
              </label>
              {currentImageUrl && (
                <Button
                  size="small"
                  variant="danger"
                  onClick={handleDelete}
                  disabled={uploading}
                >
                  Delete
                </Button>
              )}
            </div>
          </div>
        ) : (
          <label className="upload-placeholder">
            <input
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={handleFileChange}
              style={{ display: 'none' }}
            />
            <div className="upload-icon">📷</div>
            <div className="upload-text">
              Click to upload product image
              <span className="upload-hint">(JPEG, PNG, WebP - Max 2MB)</span>
            </div>
          </label>
        )}

        {file && !currentImageUrl && (
          <div className="upload-button-container">
            <Button onClick={handleUpload} disabled={uploading}>
              {uploading ? 'Uploading...' : 'Upload Image'}
            </Button>
            <Button
              variant="outline"
              onClick={() => {
                setFile(null);
                setPreview(null);
              }}
              disabled={uploading}
            >
              Cancel
            </Button>
          </div>
        )}

        {uploading && <Loading message="Processing..." />}
      </div>
    </div>
  );
};

export default ProductImageUpload;
