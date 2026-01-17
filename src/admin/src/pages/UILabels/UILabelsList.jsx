import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { uiLabelService } from '../../services/ui_labels';
import { formatDate } from '../../utils/formatting';
import Table from '../../components/common/Table';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Loading from '../../components/common/Loading';
import Modal from '../../components/common/Modal';
import Card from '../../components/common/Card';
import './UILabelsList.css';

const UILabelsList = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const storeId = user?.store_id || 1;

  const [labels, setLabels] = useState([]);
  const [loading, setLoading] = useState(true);
  const [editModal, setEditModal] = useState({ isOpen: false, label: null });
  const [deleteModal, setDeleteModal] = useState({ isOpen: false, label: null });
  const [filters, setFilters] = useState({
    language: '',
    search: '',
  });
  const [formData, setFormData] = useState({
    label_key: '',
    language_code: 'en',
    label_value: '',
  });
  const [errors, setErrors] = useState({});

  useEffect(() => {
    loadLabels();
  }, [storeId, filters.language]);

  const loadLabels = async () => {
    setLoading(true);
    try {
      const labelsData = await uiLabelService.listLabels(
        storeId,
        filters.language || undefined
      );
      setLabels(Array.isArray(labelsData) ? labelsData : []);
    } catch (error) {
      console.error('Error loading UI labels:', error);
      showError('Failed to load UI labels');
    } finally {
      setLoading(false);
    }
  };

  const handleOpenEdit = (label = null) => {
    if (label) {
      setFormData({
        label_key: label.label_key,
        language_code: label.language_code,
        label_value: label.label_value,
      });
      setEditModal({ isOpen: true, label });
    } else {
      setFormData({
        label_key: '',
        language_code: 'en',
        label_value: '',
      });
      setEditModal({ isOpen: true, label: null });
    }
    setErrors({});
  };

  const handleSave = async () => {
    const newErrors = {};

    if (!formData.label_key.trim()) {
      newErrors.label_key = 'Label key is required';
    }

    if (!formData.label_value.trim()) {
      newErrors.label_value = 'Label value is required';
    }

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    try {
      await uiLabelService.createOrUpdateLabel(storeId, formData);
      showSuccess(
        editModal.label ? 'UI label updated successfully' : 'UI label created successfully'
      );
      setEditModal({ isOpen: false, label: null });
      loadLabels();
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        'Failed to save UI label';
      showError(errorMessage);
    }
  };

  const handleDelete = async () => {
    if (!deleteModal.label) return;

    try {
      await uiLabelService.deleteLabel(
        storeId,
        deleteModal.label.label_key,
        deleteModal.label.language_code
      );
      showSuccess('UI label deleted successfully');
      setDeleteModal({ isOpen: false, label: null });
      loadLabels();
    } catch (error) {
      showError('Failed to delete UI label');
    }
  };

  const filteredLabels = labels.filter((label) => {
    if (filters.search) {
      const searchLower = filters.search.toLowerCase();
      return (
        label.label_key.toLowerCase().includes(searchLower) ||
        label.label_value.toLowerCase().includes(searchLower)
      );
    }
    return true;
  });

  // Group labels by key for better display
  const groupedLabels = filteredLabels.reduce((acc, label) => {
    if (!acc[label.label_key]) {
      acc[label.label_key] = [];
    }
    acc[label.label_key].push(label);
    return acc;
  }, {});

  const columns = [
    {
      key: 'label_key',
      header: 'Label Key',
      render: (value) => <div className="label-key">{value}</div>,
    },
    {
      key: 'translations',
      header: 'Translations',
      render: (_, row) => {
        const translations = groupedLabels[row.label_key] || [row];
        return (
          <div className="translations">
            {translations.map((t) => (
              <span key={t.id} className="translation-badge">
                <span className="lang-code">{t.language_code.toUpperCase()}</span>
                <span className="lang-value">{t.label_value}</span>
              </span>
            ))}
          </div>
        );
      },
    },
    {
      key: 'actions',
      header: 'Actions',
      width: '200px',
      render: (_, row) => {
        const translations = groupedLabels[row.label_key] || [row];
        return (
          <div className="table-actions">
            <Button
              size="small"
              variant="outline"
              onClick={() => handleOpenEdit(translations[0])}
            >
              Edit
            </Button>
            {translations.map((t) => (
              <Button
                key={t.id}
                size="small"
                variant="danger"
                onClick={() => setDeleteModal({ isOpen: true, label: t })}
              >
                Delete {t.language_code.toUpperCase()}
              </Button>
            ))}
          </div>
        );
      },
    },
  ];

  // Flatten grouped labels for table display
  const tableData = Object.values(groupedLabels).flat();

  return (
    <div className="ui-labels-list">
      <div className="page-header">
        <h1 className="page-title">UI Label Translations</h1>
        <Button onClick={() => handleOpenEdit()}>+ Add Label</Button>
      </div>

      <Card>
        <div className="filters-section">
          <Input
            placeholder="Search by key or value..."
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value })}
            className="search-input"
          />
          <Select
            placeholder="All Languages"
            value={filters.language}
            onChange={(e) => {
              setFilters({ ...filters, language: e.target.value });
            }}
            options={[
              { value: '', label: 'All Languages' },
              { value: 'en', label: 'English' },
              { value: 'fr', label: 'French' },
              { value: 'zh', label: 'Chinese' },
            ]}
          />
        </div>

        {loading ? (
          <Loading message="Loading UI labels..." />
        ) : (
          <Table
            columns={columns}
            data={tableData}
            emptyMessage="No UI labels found. Create your first label to start managing translations."
          />
        )}
      </Card>

      <Modal
        isOpen={editModal.isOpen}
        onClose={() => setEditModal({ isOpen: false, label: null })}
        title={editModal.label ? 'Edit UI Label' : 'Create UI Label'}
        footer={
          <>
            <Button
              variant="outline"
              onClick={() => setEditModal({ isOpen: false, label: null })}
            >
              Cancel
            </Button>
            <Button onClick={handleSave}>Save</Button>
          </>
        }
      >
        <div className="label-form">
          <Input
            label="Label Key"
            value={formData.label_key}
            onChange={(e) => {
              setFormData({ ...formData, label_key: e.target.value });
              if (errors.label_key) setErrors({ ...errors, label_key: '' });
            }}
            error={errors.label_key}
            required
            placeholder="e.g., product.name, button.save"
            disabled={!!editModal.label}
            helperText={editModal.label ? 'Label key cannot be changed' : 'Unique identifier for this label'}
          />
          <Select
            label="Language"
            value={formData.language_code}
            onChange={(e) => setFormData({ ...formData, language_code: e.target.value })}
            options={[
              { value: 'en', label: 'English' },
              { value: 'fr', label: 'French' },
              { value: 'zh', label: 'Chinese' },
            ]}
          />
          <Input
            label="Label Value"
            value={formData.label_value}
            onChange={(e) => {
              setFormData({ ...formData, label_value: e.target.value });
              if (errors.label_value) setErrors({ ...errors, label_value: '' });
            }}
            error={errors.label_value}
            required
            placeholder="Enter the translated text"
            helperText="The actual text that will be displayed"
          />
        </div>
      </Modal>

      <Modal
        isOpen={deleteModal.isOpen}
        onClose={() => setDeleteModal({ isOpen: false, label: null })}
        title="Delete UI Label"
        footer={
          <>
            <Button
              variant="outline"
              onClick={() => setDeleteModal({ isOpen: false, label: null })}
            >
              Cancel
            </Button>
            <Button variant="danger" onClick={handleDelete}>
              Delete
            </Button>
          </>
        }
      >
        <p>
          Are you sure you want to delete the {deleteModal.label?.language_code.toUpperCase()}{' '}
          translation for "{deleteModal.label?.label_key}"? This action cannot be undone.
        </p>
      </Modal>
    </div>
  );
};

export default UILabelsList;
