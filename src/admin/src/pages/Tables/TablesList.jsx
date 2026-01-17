import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { tableService } from '../../services/tables';
import Table from '../../components/common/Table';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import Modal from '../../components/common/Modal';
import Card from '../../components/common/Card';
import './TablesList.css';

const TablesList = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const storeId = user?.store_id || 1;

  const [tables, setTables] = useState([]);
  const [loading, setLoading] = useState(true);
  const [deleteModal, setDeleteModal] = useState({ isOpen: false, table: null });

  useEffect(() => {
    loadTables();
  }, [storeId]);

  const loadTables = async () => {
    setLoading(true);
    try {
      const tablesData = await tableService.listTables(storeId);
      setTables(tablesData);
    } catch (error) {
      console.error('Error loading tables:', error);
      showError('Failed to load tables');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteModal.table) return;

    try {
      await tableService.deleteTable(deleteModal.table.id);
      showSuccess('Table deleted successfully');
      setDeleteModal({ isOpen: false, table: null });
      loadTables();
    } catch (error) {
      showError('Failed to delete table');
    }
  };

  const handleToggleActive = async (table) => {
    try {
      await tableService.updateTable(table.id, {
        ...table,
        is_active: !table.is_active,
      });
      showSuccess(`Table ${!table.is_active ? 'activated' : 'deactivated'}`);
      loadTables();
    } catch (error) {
      showError('Failed to update table');
    }
  };

  const columns = [
    {
      key: 'name_or_number',
      header: 'Table Name/Number',
      render: (value) => <div className="table-name">{value}</div>,
    },
    {
      key: 'area',
      header: 'Area',
      render: (value) => value || '-',
    },
    {
      key: 'capacity',
      header: 'Capacity',
      render: (value) => value || '-',
    },
    {
      key: 'is_active',
      header: 'Status',
      render: (value) => (
        <span className={`badge ${value ? 'badge-active' : 'badge-inactive'}`}>
          {value ? 'Active' : 'Inactive'}
        </span>
      ),
    },
    {
      key: 'actions',
      header: 'Actions',
      width: '200px',
      render: (_, row) => (
        <div className="table-actions">
          <Button
            size="small"
            variant="outline"
            onClick={() => navigate(`/tables/${row.id}`)}
          >
            Edit
          </Button>
          <Button
            size="small"
            variant={row.is_active ? 'secondary' : 'success'}
            onClick={() => handleToggleActive(row)}
          >
            {row.is_active ? 'Deactivate' : 'Activate'}
          </Button>
          <Button
            size="small"
            variant="danger"
            onClick={() => setDeleteModal({ isOpen: true, table: row })}
          >
            Delete
          </Button>
        </div>
      ),
    },
  ];

  return (
    <div className="tables-list">
      <div className="page-header">
        <h1 className="page-title">Dining Tables</h1>
        <Button onClick={() => navigate('/tables/new')}>
          + Add Table
        </Button>
      </div>

      <Card>
        {loading ? (
          <Loading message="Loading tables..." />
        ) : (
          <Table
            columns={columns}
            data={tables}
            emptyMessage="No tables found. Create your first table to enable dine-in ordering."
          />
        )}
      </Card>

      <Modal
        isOpen={deleteModal.isOpen}
        onClose={() => setDeleteModal({ isOpen: false, table: null })}
        title="Delete Table"
        footer={
          <>
            <Button
              variant="outline"
              onClick={() => setDeleteModal({ isOpen: false, table: null })}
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
          Are you sure you want to delete "{deleteModal.table?.name_or_number}"? This action cannot be undone.
        </p>
      </Modal>
    </div>
  );
};

export default TablesList;
