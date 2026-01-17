import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { storeService } from '../../services/stores';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Loading from '../../components/common/Loading';
import Card from '../../components/common/Card';
import './StoreBranding.css';

const StoreBranding = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const storeId = user?.store_id || 1;

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [store, setStore] = useState(null);
  const [themeData, setThemeData] = useState({
    theme_primary_color: '',
    theme_secondary_color: '',
    theme_text_color: '',
    theme_font_family: '',
    theme_font_size: '',
  });
  const [uploading, setUploading] = useState({
    icon: false,
    logo: false,
    background: false,
  });

  useEffect(() => {
    loadStore();
  }, [storeId]);

  const loadStore = async () => {
    setLoading(true);
    try {
      const storeData = await storeService.getStore(storeId);
      setStore(storeData);
      setThemeData({
        theme_primary_color: storeData.theme_primary_color || '',
        theme_secondary_color: storeData.theme_secondary_color || '',
        theme_text_color: storeData.theme_text_color || '',
        theme_font_family: storeData.theme_font_family || '',
        theme_font_size: storeData.theme_font_size || '',
      });
    } catch (error) {
      console.error('Error loading store:', error);
      showError('Failed to load store information');
    } finally {
      setLoading(false);
    }
  };

  const handleImageUpload = async (type, file) => {
    if (!file) return;

    // Validate file type
    if (!file.type.startsWith('image/')) {
      showError('Please select an image file');
      return;
    }

    // Validate file size (5MB max)
    if (file.size > 5 * 1024 * 1024) {
      showError('Image size must be less than 5MB');
      return;
    }

    setUploading({ ...uploading, [type]: true });
    try {
      let response;
      if (type === 'icon') {
        response = await storeService.uploadBrandingIcon(storeId, file);
      } else if (type === 'logo') {
        response = await storeService.uploadBrandingLogo(storeId, file);
      } else if (type === 'background') {
        response = await storeService.uploadBrandingBackground(storeId, file);
      }

      showSuccess(`${type === 'icon' ? 'Icon' : type === 'logo' ? 'Logo' : 'Background'} uploaded successfully`);
      loadStore();
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        `Failed to upload ${type}`;
      showError(errorMessage);
    } finally {
      setUploading({ ...uploading, [type]: false });
    }
  };

  const handleDeleteImage = async (type) => {
    if (!window.confirm(`Are you sure you want to delete the ${type}?`)) {
      return;
    }

    try {
      if (type === 'icon') {
        await storeService.deleteBrandingIcon(storeId);
      } else if (type === 'logo') {
        await storeService.deleteBrandingLogo(storeId);
      } else if (type === 'background') {
        await storeService.deleteBrandingBackground(storeId);
      }
      showSuccess(`${type === 'icon' ? 'Icon' : type === 'logo' ? 'Logo' : 'Background'} deleted successfully`);
      loadStore();
    } catch (error) {
      showError(`Failed to delete ${type}`);
    }
  };

  const handleThemeUpdate = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await storeService.updateTheme(storeId, themeData);
      showSuccess('Theme updated successfully');
      loadStore();
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        'Failed to update theme';
      showError(errorMessage);
    } finally {
      setSaving(false);
    }
  };

  const getImageUrl = (url) => {
    if (!url) return null;
    if (url.startsWith('http')) return url;
    return `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}${url}`;
  };

  if (loading) {
    return <Loading fullScreen message="Loading branding settings..." />;
  }

  return (
    <div className="store-branding">
      <div className="page-header">
        <h1 className="page-title">Store Branding & Theme</h1>
      </div>

      <div className="branding-sections">
        <Card>
          <h2 className="section-title">Branding Images</h2>
          <div className="branding-images">
            <div className="image-upload-section">
              <h3>Store Icon</h3>
              {store?.icon_url ? (
                <div className="image-preview">
                  <img src={getImageUrl(store.icon_url)} alt="Store Icon" />
                  <div className="image-actions">
                    <label className="upload-button">
                      <input
                        type="file"
                        accept="image/*"
                        onChange={(e) => handleImageUpload('icon', e.target.files[0])}
                        disabled={uploading.icon}
                        style={{ display: 'none' }}
                      />
                      {uploading.icon ? 'Uploading...' : 'Replace'}
                    </label>
                    <Button
                      variant="danger"
                      size="small"
                      onClick={() => handleDeleteImage('icon')}
                    >
                      Delete
                    </Button>
                  </div>
                </div>
              ) : (
                <div className="image-upload">
                  <label className="upload-button">
                    <input
                      type="file"
                      accept="image/*"
                      onChange={(e) => handleImageUpload('icon', e.target.files[0])}
                      disabled={uploading.icon}
                      style={{ display: 'none' }}
                    />
                    {uploading.icon ? 'Uploading...' : '+ Upload Icon'}
                  </label>
                </div>
              )}
            </div>

            <div className="image-upload-section">
              <h3>Store Logo</h3>
              {store?.logo_url ? (
                <div className="image-preview">
                  <img src={getImageUrl(store.logo_url)} alt="Store Logo" />
                  <div className="image-actions">
                    <label className="upload-button">
                      <input
                        type="file"
                        accept="image/*"
                        onChange={(e) => handleImageUpload('logo', e.target.files[0])}
                        disabled={uploading.logo}
                        style={{ display: 'none' }}
                      />
                      {uploading.logo ? 'Uploading...' : 'Replace'}
                    </label>
                    <Button
                      variant="danger"
                      size="small"
                      onClick={() => handleDeleteImage('logo')}
                    >
                      Delete
                    </Button>
                  </div>
                </div>
              ) : (
                <div className="image-upload">
                  <label className="upload-button">
                    <input
                      type="file"
                      accept="image/*"
                      onChange={(e) => handleImageUpload('logo', e.target.files[0])}
                      disabled={uploading.logo}
                      style={{ display: 'none' }}
                    />
                    {uploading.logo ? 'Uploading...' : '+ Upload Logo'}
                  </label>
                </div>
              )}
            </div>

            <div className="image-upload-section">
              <h3>Background Image</h3>
              {store?.background_image_url ? (
                <div className="image-preview">
                  <img src={getImageUrl(store.background_image_url)} alt="Background" />
                  <div className="image-actions">
                    <label className="upload-button">
                      <input
                        type="file"
                        accept="image/*"
                        onChange={(e) => handleImageUpload('background', e.target.files[0])}
                        disabled={uploading.background}
                        style={{ display: 'none' }}
                      />
                      {uploading.background ? 'Uploading...' : 'Replace'}
                    </label>
                    <Button
                      variant="danger"
                      size="small"
                      onClick={() => handleDeleteImage('background')}
                    >
                      Delete
                    </Button>
                  </div>
                </div>
              ) : (
                <div className="image-upload">
                  <label className="upload-button">
                    <input
                      type="file"
                      accept="image/*"
                      onChange={(e) => handleImageUpload('background', e.target.files[0])}
                      disabled={uploading.background}
                      style={{ display: 'none' }}
                    />
                    {uploading.background ? 'Uploading...' : '+ Upload Background'}
                  </label>
                </div>
              )}
            </div>
          </div>
        </Card>

        <Card>
          <h2 className="section-title">Theme Settings</h2>
          <form onSubmit={handleThemeUpdate} className="theme-form">
            <div className="form-row">
              <Input
                label="Primary Color"
                type="color"
                value={themeData.theme_primary_color || '#000000'}
                onChange={(e) =>
                  setThemeData({ ...themeData, theme_primary_color: e.target.value })
                }
              />
              <Input
                label="Secondary Color"
                type="color"
                value={themeData.theme_secondary_color || '#000000'}
                onChange={(e) =>
                  setThemeData({ ...themeData, theme_secondary_color: e.target.value })
                }
              />
            </div>
            <Input
              label="Text Color"
              type="color"
              value={themeData.theme_text_color || '#000000'}
              onChange={(e) =>
                setThemeData({ ...themeData, theme_text_color: e.target.value })
              }
            />
            <div className="form-row">
              <Input
                label="Font Family"
                value={themeData.theme_font_family}
                onChange={(e) =>
                  setThemeData({ ...themeData, theme_font_family: e.target.value })
                }
                placeholder="e.g., Arial, sans-serif"
              />
              <Input
                label="Font Size"
                value={themeData.theme_font_size}
                onChange={(e) =>
                  setThemeData({ ...themeData, theme_font_size: e.target.value })
                }
                placeholder="e.g., 16px, 1rem"
              />
            </div>
            <div className="form-actions">
              <Button type="submit" disabled={saving}>
                {saving ? 'Saving...' : 'Save Theme'}
              </Button>
            </div>
          </form>
        </Card>
      </div>
    </div>
  );
};

export default StoreBranding;
