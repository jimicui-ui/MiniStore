import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { storeService } from '../../services/stores';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import Card from '../../components/common/Card';
import './StoreSettings.css';

const StoreSettings = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const storeId = user?.store_id || 1;

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    timezone: 'America/New_York',
    currency: 'USD',
    tax_rate: '0.00',
    is_open: true,
    address: '',
    phone: '',
    email: '',
    default_language: 'en',
    supported_languages: ['en'],
    receipt_printer_width: 80,
  });
  const [errors, setErrors] = useState({});

  useEffect(() => {
    loadStoreSettings();
  }, [storeId]);

  const loadStoreSettings = async () => {
    setLoading(true);
    try {
      const store = await storeService.getStore(storeId);
      const languages = await storeService.getStoreLanguages(storeId);
      
      setFormData({
        name: store.name || '',
        timezone: store.timezone || 'America/New_York',
        currency: store.currency || 'USD',
        tax_rate: store.tax_rate ? (store.tax_rate * 100).toFixed(2) : '0.00',
        is_open: store.is_open !== undefined ? store.is_open : true,
        address: store.address || '',
        phone: store.phone || '',
        email: store.email || '',
        default_language: languages.default_language || 'en',
        supported_languages: languages.supported_languages || ['en'],
        receipt_printer_width: store.receipt_printer_width || 80,
      });
    } catch (error) {
      console.error('Error loading store settings:', error);
      showError('Failed to load store settings');
    } finally {
      setLoading(false);
    }
  };

  const validate = () => {
    const newErrors = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Store name is required';
    }

    const taxRate = parseFloat(formData.tax_rate);
    if (isNaN(taxRate) || taxRate < 0 || taxRate > 100) {
      newErrors.tax_rate = 'Tax rate must be between 0 and 100';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!validate()) {
      return;
    }

    setSaving(true);
    try {
      const submitData = {
        name: formData.name,
        timezone: formData.timezone,
        currency: formData.currency,
        tax_rate: parseFloat(formData.tax_rate) / 100, // Convert percentage to decimal
        is_open: formData.is_open,
        address: formData.address || null,
        phone: formData.phone || null,
        email: formData.email || null,
        receipt_printer_width: parseInt(formData.receipt_printer_width),
      };

      await storeService.updateStore(storeId, submitData);
      
      // Update language settings separately
      await storeService.updateStoreLanguages(storeId, {
        default_language: formData.default_language,
        supported_languages: formData.supported_languages,
      });

      showSuccess('Store settings updated successfully');
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        'Failed to update store settings';
      showError(errorMessage);
    } finally {
      setSaving(false);
    }
  };

  const handleChange = (field, value) => {
    setFormData({ ...formData, [field]: value });
    if (errors[field]) {
      setErrors({ ...errors, [field]: '' });
    }
  };

  const handleLanguageToggle = (language) => {
    const current = formData.supported_languages;
    if (current.includes(language)) {
      // Can't remove default language
      if (language === formData.default_language) {
        showError('Cannot remove default language');
        return;
      }
      setFormData({
        ...formData,
        supported_languages: current.filter((lang) => lang !== language),
      });
    } else {
      setFormData({
        ...formData,
        supported_languages: [...current, language],
      });
    }
  };

  if (loading) {
    return <Loading fullScreen message="Loading store settings..." />;
  }

  return (
    <div className="store-settings">
      <div className="page-header">
        <h1 className="page-title">Store Settings</h1>
        <div className="header-actions">
          <Link to="/settings/hours">
            <Button variant="outline">Manage Store Hours</Button>
          </Link>
          <Link to="/settings/branding">
            <Button variant="outline">Branding & Theme</Button>
          </Link>
        </div>
      </div>

      <form onSubmit={handleSubmit}>
        {/* Basic Information */}
        <Card title="Basic Information">
          <div className="form-grid">
            <Input
              label="Store Name"
              value={formData.name}
              onChange={(e) => handleChange('name', e.target.value)}
              error={errors.name}
              required
              placeholder="Enter store name"
            />
            <Select
              label="Timezone"
              value={formData.timezone}
              onChange={(e) => handleChange('timezone', e.target.value)}
              options={[
                { value: 'America/New_York', label: 'Eastern Time (ET)' },
                { value: 'America/Chicago', label: 'Central Time (CT)' },
                { value: 'America/Denver', label: 'Mountain Time (MT)' },
                { value: 'America/Los_Angeles', label: 'Pacific Time (PT)' },
                { value: 'UTC', label: 'UTC' },
              ]}
            />
            <Select
              label="Currency"
              value={formData.currency}
              onChange={(e) => handleChange('currency', e.target.value)}
              options={[
                { value: 'USD', label: 'USD ($)' },
                { value: 'EUR', label: 'EUR (€)' },
                { value: 'GBP', label: 'GBP (£)' },
                { value: 'CAD', label: 'CAD (C$)' },
              ]}
            />
            <Input
              label="Tax Rate (%)"
              type="number"
              step="0.01"
              min="0"
              max="100"
              value={formData.tax_rate}
              onChange={(e) => handleChange('tax_rate', e.target.value)}
              error={errors.tax_rate}
              helperText="Enter tax rate as percentage (e.g., 10 for 10%)"
              placeholder="0.00"
            />
            <div className="form-group">
              <label className="form-label">Store Status</label>
              <select
                className="form-select"
                value={formData.is_open ? 'true' : 'false'}
                onChange={(e) => handleChange('is_open', e.target.value === 'true')}
              >
                <option value="true">Open</option>
                <option value="false">Closed</option>
              </select>
            </div>
          </div>
        </Card>

        {/* Contact Information */}
        <Card title="Contact Information">
          <div className="form-grid">
            <Input
              label="Address"
              value={formData.address}
              onChange={(e) => handleChange('address', e.target.value)}
              placeholder="Enter store address"
            />
            <Input
              label="Phone"
              type="tel"
              value={formData.phone}
              onChange={(e) => handleChange('phone', e.target.value)}
              placeholder="Enter phone number"
            />
            <Input
              label="Email"
              type="email"
              value={formData.email}
              onChange={(e) => handleChange('email', e.target.value)}
              placeholder="Enter email address"
            />
          </div>
        </Card>

        {/* Language Configuration */}
        <Card title="Language Configuration">
          <div className="form-grid">
            <Select
              label="Default Language"
              value={formData.default_language}
              onChange={(e) => handleChange('default_language', e.target.value)}
              options={[
                { value: 'en', label: 'English' },
                { value: 'fr', label: 'Français' },
                { value: 'zh', label: '中文' },
              ]}
            />
            <div className="form-group">
              <label className="form-label">Supported Languages</label>
              <div className="language-checkboxes">
                {[
                  { code: 'en', label: 'English' },
                  { code: 'fr', label: 'Français' },
                  { code: 'zh', label: '中文' },
                ].map((lang) => (
                  <label key={lang.code} className="language-checkbox">
                    <input
                      type="checkbox"
                      checked={formData.supported_languages.includes(lang.code)}
                      onChange={() => handleLanguageToggle(lang.code)}
                      disabled={lang.code === formData.default_language}
                    />
                    <span>{lang.label}</span>
                    {lang.code === formData.default_language && (
                      <span className="default-badge">(Default)</span>
                    )}
                  </label>
                ))}
              </div>
            </div>
          </div>
        </Card>

        {/* Receipt Settings */}
        <Card title="Receipt Settings">
          <Select
            label="Receipt Printer Width"
            value={formData.receipt_printer_width.toString()}
            onChange={(e) => handleChange('receipt_printer_width', parseInt(e.target.value))}
            options={[
              { value: '58', label: '2" (58mm / 48 characters)' },
              { value: '80', label: '3" (80mm / 64 characters) - Default' },
              { value: '112', label: '4" (112mm / 80 characters)' },
            ]}
            helperText="Select the width of your receipt printer"
          />
        </Card>

        <div className="form-actions">
          <Button type="submit" disabled={saving}>
            {saving ? 'Saving...' : 'Save Settings'}
          </Button>
        </div>
      </form>
    </div>
  );
};

export default StoreSettings;
