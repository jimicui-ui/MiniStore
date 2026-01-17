import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { productOptionService } from '../../services/product_options';
import { productService } from '../../services/products';
import { formatCurrency } from '../../utils/formatting';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Modal from '../../components/common/Modal';
import Card from '../../components/common/Card';
import './ProductOptions.css';

const ProductOptions = ({ productId }) => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const storeId = user?.store_id || 1;

  const [options, setOptions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [optionModal, setOptionModal] = useState({ isOpen: false, option: null });
  const [valueModal, setValueModal] = useState({ isOpen: false, optionId: null, value: null });
  const [optionForm, setOptionForm] = useState({
    name: '',
    selection_type: 'single',
    is_required: false,
    min_select: 0,
    max_select: null,
    sort_order: 0,
  });
  const [valueForm, setValueForm] = useState({
    name: '',
    price_delta: '0.00',
    is_active: true,
    sort_order: 0,
  });

  useEffect(() => {
    if (productId && productId !== 'new') {
      loadOptions();
    }
  }, [productId]);

  const loadOptions = async () => {
    setLoading(true);
    try {
      const product = await productService.getProduct(productId);
      // Options might be included in the product response or might need to be fetched separately
      // For now, we'll check if options exist in the response
      if (product.options && Array.isArray(product.options)) {
        setOptions(product.options);
      } else {
        // If options are not included, we'll start with an empty array
        // The backend might need to be updated to include options in the product response
        setOptions([]);
      }
    } catch (error) {
      console.error('Error loading product options:', error);
      showError('Failed to load product options');
      setOptions([]);
    } finally {
      setLoading(false);
    }
  };

  const handleOpenOptionModal = (option = null) => {
    if (option) {
      setOptionForm({
        name: option.name,
        selection_type: option.selection_type,
        is_required: option.is_required,
        min_select: option.min_select || 0,
        max_select: option.max_select || null,
        sort_order: option.sort_order || 0,
      });
      setOptionModal({ isOpen: true, option });
    } else {
      setOptionForm({
        name: '',
        selection_type: 'single',
        is_required: false,
        min_select: 0,
        max_select: null,
        sort_order: 0,
      });
      setOptionModal({ isOpen: true, option: null });
    }
  };

  const handleSaveOption = async () => {
    if (!optionForm.name.trim()) {
      showError('Option name is required');
      return;
    }

    try {
      const optionData = {
        store_id: storeId,
        product_id: parseInt(productId),
        ...optionForm,
        max_select: optionForm.max_select || null,
      };

      if (optionModal.option) {
        await productOptionService.updateOption(optionModal.option.id, optionData);
        showSuccess('Option updated successfully');
      } else {
        await productOptionService.createOption(optionData);
        showSuccess('Option created successfully');
      }
      setOptionModal({ isOpen: false, option: null });
      loadOptions();
    } catch (error) {
      showError('Failed to save option');
    }
  };

  const handleDeleteOption = async (optionId) => {
    if (!window.confirm('Are you sure you want to delete this option? All values will be deleted.')) {
      return;
    }

    try {
      await productOptionService.deleteOption(optionId);
      showSuccess('Option deleted successfully');
      loadOptions();
    } catch (error) {
      showError('Failed to delete option');
    }
  };

  const handleOpenValueModal = (optionId, value = null) => {
    if (value) {
      setValueForm({
        name: value.name,
        price_delta: value.price_delta?.toString() || '0.00',
        is_active: value.is_active !== undefined ? value.is_active : true,
        sort_order: value.sort_order || 0,
      });
      setValueModal({ isOpen: true, optionId, value });
    } else {
      setValueForm({
        name: '',
        price_delta: '0.00',
        is_active: true,
        sort_order: 0,
      });
      setValueModal({ isOpen: true, optionId, value: null });
    }
  };

  const handleSaveValue = async () => {
    if (!valueForm.name.trim()) {
      showError('Value name is required');
      return;
    }

    try {
      const valueData = {
        store_id: storeId,
        ...valueForm,
        price_delta: parseFloat(valueForm.price_delta) || 0,
      };

      if (valueModal.value) {
        await productOptionService.updateOptionValue(valueModal.value.id, valueData);
        showSuccess('Value updated successfully');
      } else {
        await productOptionService.createOptionValue(valueModal.optionId, valueData);
        showSuccess('Value created successfully');
      }
      setValueModal({ isOpen: false, optionId: null, value: null });
      loadOptions();
    } catch (error) {
      showError('Failed to save value');
    }
  };

  const handleDeleteValue = async (valueId) => {
    if (!window.confirm('Are you sure you want to delete this value?')) {
      return;
    }

    try {
      await productOptionService.deleteOptionValue(valueId);
      showSuccess('Value deleted successfully');
      loadOptions();
    } catch (error) {
      showError('Failed to delete value');
    }
  };

  if (!productId || productId === 'new') {
    return (
      <Card>
        <p className="info-message">Save the product first to manage options and modifiers.</p>
      </Card>
    );
  }

  return (
    <div className="product-options">
      <div className="options-header">
        <h3>Product Options & Modifiers</h3>
        <Button size="small" onClick={() => handleOpenOptionModal()}>
          + Add Option Group
        </Button>
      </div>

      {loading ? (
        <p>Loading options...</p>
      ) : options.length === 0 ? (
        <p className="info-message">No options configured. Add option groups to allow customers to customize this product.</p>
      ) : (
        <div className="options-list">
          {options.map((option) => (
            <Card key={option.id} className="option-card">
              <div className="option-header">
                <div className="option-info">
                  <h4>{option.name}</h4>
                  <span className="option-badge">
                    {option.selection_type === 'single' ? 'Single' : 'Multiple'} Selection
                    {option.is_required && ' • Required'}
                  </span>
                </div>
                <div className="option-actions">
                  <Button
                    size="small"
                    variant="outline"
                    onClick={() => handleOpenValueModal(option.id)}
                  >
                    + Add Value
                  </Button>
                  <Button
                    size="small"
                    variant="outline"
                    onClick={() => handleOpenOptionModal(option)}
                  >
                    Edit
                  </Button>
                  <Button
                    size="small"
                    variant="danger"
                    onClick={() => handleDeleteOption(option.id)}
                  >
                    Delete
                  </Button>
                </div>
              </div>

              {option.values && option.values.length > 0 ? (
                <div className="values-list">
                  {option.values.map((value) => (
                    <div key={value.id} className="value-item">
                      <div className="value-info">
                        <span className="value-name">{value.name}</span>
                        {value.price_delta !== 0 && (
                          <span className="value-price">
                            {value.price_delta > 0 ? '+' : ''}
                            {formatCurrency(value.price_delta)}
                          </span>
                        )}
                        {!value.is_active && <span className="inactive-badge">Inactive</span>}
                      </div>
                      <div className="value-actions">
                        <Button
                          size="small"
                          variant="outline"
                          onClick={() => handleOpenValueModal(option.id, value)}
                        >
                          Edit
                        </Button>
                        <Button
                          size="small"
                          variant="danger"
                          onClick={() => handleDeleteValue(value.id)}
                        >
                          Delete
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="no-values">No values added yet</p>
              )}
            </Card>
          ))}
        </div>
      )}

      {/* Option Modal */}
      <Modal
        isOpen={optionModal.isOpen}
        onClose={() => setOptionModal({ isOpen: false, option: null })}
        title={optionModal.option ? 'Edit Option Group' : 'Create Option Group'}
        footer={
          <>
            <Button
              variant="outline"
              onClick={() => setOptionModal({ isOpen: false, option: null })}
            >
              Cancel
            </Button>
            <Button onClick={handleSaveOption}>Save</Button>
          </>
        }
      >
        <div className="option-form">
          <Input
            label="Option Name"
            value={optionForm.name}
            onChange={(e) => setOptionForm({ ...optionForm, name: e.target.value })}
            required
            placeholder="e.g., Size, Toppings, Extras"
          />
          <Select
            label="Selection Type"
            value={optionForm.selection_type}
            onChange={(e) => setOptionForm({ ...optionForm, selection_type: e.target.value })}
            options={[
              { value: 'single', label: 'Single Selection' },
              { value: 'multi', label: 'Multiple Selection' },
            ]}
          />
          <div className="form-checkbox">
            <label>
              <input
                type="checkbox"
                checked={optionForm.is_required}
                onChange={(e) => setOptionForm({ ...optionForm, is_required: e.target.checked })}
              />
              Required (customer must select at least one)
            </label>
          </div>
          {optionForm.selection_type === 'multi' && (
            <div className="form-row">
              <Input
                label="Min Select"
                type="number"
                min="0"
                value={optionForm.min_select}
                onChange={(e) => setOptionForm({ ...optionForm, min_select: parseInt(e.target.value) || 0 })}
              />
              <Input
                label="Max Select (0 = unlimited)"
                type="number"
                min="0"
                value={optionForm.max_select || ''}
                onChange={(e) => setOptionForm({ ...optionForm, max_select: e.target.value ? parseInt(e.target.value) : null })}
              />
            </div>
          )}
          <Input
            label="Sort Order"
            type="number"
            value={optionForm.sort_order}
            onChange={(e) => setOptionForm({ ...optionForm, sort_order: parseInt(e.target.value) || 0 })}
            helperText="Lower numbers appear first"
          />
        </div>
      </Modal>

      {/* Value Modal */}
      <Modal
        isOpen={valueModal.isOpen}
        onClose={() => setValueModal({ isOpen: false, optionId: null, value: null })}
        title={valueModal.value ? 'Edit Option Value' : 'Create Option Value'}
        footer={
          <>
            <Button
              variant="outline"
              onClick={() => setValueModal({ isOpen: false, optionId: null, value: null })}
            >
              Cancel
            </Button>
            <Button onClick={handleSaveValue}>Save</Button>
          </>
        }
      >
        <div className="value-form">
          <Input
            label="Value Name"
            value={valueForm.name}
            onChange={(e) => setValueForm({ ...valueForm, name: e.target.value })}
            required
            placeholder="e.g., Small, Large, Extra Cheese"
          />
          <Input
            label="Price Delta"
            type="number"
            step="0.01"
            value={valueForm.price_delta}
            onChange={(e) => setValueForm({ ...valueForm, price_delta: e.target.value })}
            helperText="Additional cost (positive) or discount (negative)"
          />
          <div className="form-checkbox">
            <label>
              <input
                type="checkbox"
                checked={valueForm.is_active}
                onChange={(e) => setValueForm({ ...valueForm, is_active: e.target.checked })}
              />
              Active
            </label>
          </div>
          <Input
            label="Sort Order"
            type="number"
            value={valueForm.sort_order}
            onChange={(e) => setValueForm({ ...valueForm, sort_order: parseInt(e.target.value) || 0 })}
            helperText="Lower numbers appear first"
          />
        </div>
      </Modal>
    </div>
  );
};

export default ProductOptions;
