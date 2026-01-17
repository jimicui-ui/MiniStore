import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { userService } from '../../services/users';
import { formatDate } from '../../utils/formatting';
import { USER_STATUS } from '../../utils/constants';
import Table from '../../components/common/Table';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Loading from '../../components/common/Loading';
import Modal from '../../components/common/Modal';
import Card from '../../components/common/Card';
import './UsersList.css';

const UsersList = () => {
  const { user: currentUser } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const storeId = currentUser?.store_id || 1;

  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    status: '',
    search: '',
  });
  const [pagination, setPagination] = useState({
    page: 1,
    limit: 20,
    total: 0,
    total_pages: 0,
  });
  const [deleteModal, setDeleteModal] = useState({ isOpen: false, user: null });

  useEffect(() => {
    loadUsers();
  }, [storeId, filters, pagination.page]);

  const loadUsers = async () => {
    setLoading(true);
    try {
      const params = {
        store_id: storeId,
        page: pagination.page,
        limit: pagination.limit,
      };

      if (filters.status) params.status = filters.status;
      if (filters.search) params.search = filters.search;

      const response = await userService.listUsers(params);
      setUsers(response.data || []);
      setPagination({
        ...pagination,
        total: response.pagination?.total || 0,
        total_pages: response.pagination?.total_pages || 0,
      });
    } catch (error) {
      console.error('Error loading users:', error);
      showError('Failed to load users');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteModal.user) return;

    // Prevent deleting yourself
    if (deleteModal.user.id === currentUser?.id) {
      showError('You cannot delete your own account');
      setDeleteModal({ isOpen: false, user: null });
      return;
    }

    try {
      await userService.deleteUser(deleteModal.user.id);
      showSuccess('User deleted successfully');
      setDeleteModal({ isOpen: false, user: null });
      loadUsers();
    } catch (error) {
      showError('Failed to delete user');
    }
  };

  const handleToggleStatus = async (user) => {
    // Prevent deactivating yourself
    if (user.id === currentUser?.id && user.status === USER_STATUS.ACTIVE) {
      showError('You cannot deactivate your own account');
      return;
    }

    try {
      const newStatus = user.status === USER_STATUS.ACTIVE
        ? USER_STATUS.DISABLED
        : USER_STATUS.ACTIVE;
      await userService.updateUser(user.id, { status: newStatus });
      showSuccess(`User ${newStatus === USER_STATUS.ACTIVE ? 'activated' : 'deactivated'}`);
      loadUsers();
    } catch (error) {
      showError('Failed to update user status');
    }
  };

  const columns = [
    {
      key: 'email',
      header: 'Email',
      render: (value, row) => (
        <div>
          <div className="user-email">{value}</div>
          <div className="user-name">{row.display_name || 'No name'}</div>
        </div>
      ),
    },
    {
      key: 'roles',
      header: 'Roles',
      render: (value) => (
        <div className="roles-list">
          {value && value.length > 0 ? (
            value.map((role, idx) => (
              <span key={idx} className="role-badge">
                {role.name || role}
              </span>
            ))
          ) : (
            <span className="text-muted">No roles</span>
          )}
        </div>
      ),
    },
    {
      key: 'status',
      header: 'Status',
      render: (value) => (
        <span className={`badge ${value === USER_STATUS.ACTIVE ? 'badge-active' : 'badge-inactive'}`}>
          {value === USER_STATUS.ACTIVE ? 'Active' : 'Disabled'}
        </span>
      ),
    },
    {
      key: 'created_at',
      header: 'Created',
      render: (value) => formatDate(value, 'short'),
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
            onClick={() => navigate(`/users/${row.id}`)}
          >
            Edit
          </Button>
          <Button
            size="small"
            variant={row.status === USER_STATUS.ACTIVE ? 'secondary' : 'success'}
            onClick={() => handleToggleStatus(row)}
            disabled={row.id === currentUser?.id}
          >
            {row.status === USER_STATUS.ACTIVE ? 'Deactivate' : 'Activate'}
          </Button>
          <Button
            size="small"
            variant="danger"
            onClick={() => setDeleteModal({ isOpen: true, user: row })}
            disabled={row.id === currentUser?.id}
          >
            Delete
          </Button>
        </div>
      ),
    },
  ];

  return (
    <div className="users-list">
      <div className="page-header">
        <h1 className="page-title">Users</h1>
        <Button onClick={() => navigate('/users/new')}>
          + Add User
        </Button>
      </div>

      <Card>
        <div className="filters-section">
          <Input
            placeholder="Search users..."
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value })}
            className="search-input"
          />
          <Select
            placeholder="All Status"
            value={filters.status}
            onChange={(e) => setFilters({ ...filters, status: e.target.value })}
            options={[
              { value: '', label: 'All Status' },
              { value: USER_STATUS.ACTIVE, label: 'Active' },
              { value: USER_STATUS.DISABLED, label: 'Disabled' },
            ]}
          />
        </div>

        {loading ? (
          <Loading message="Loading users..." />
        ) : (
          <>
            <Table
              columns={columns}
              data={users}
              emptyMessage="No users found"
            />
            {pagination.total_pages > 1 && (
              <div className="pagination">
                <Button
                  size="small"
                  variant="outline"
                  disabled={pagination.page === 1}
                  onClick={() => setPagination({ ...pagination, page: pagination.page - 1 })}
                >
                  Previous
                </Button>
                <span className="pagination-info">
                  Page {pagination.page} of {pagination.total_pages} ({pagination.total} total)
                </span>
                <Button
                  size="small"
                  variant="outline"
                  disabled={pagination.page >= pagination.total_pages}
                  onClick={() => setPagination({ ...pagination, page: pagination.page + 1 })}
                >
                  Next
                </Button>
              </div>
            )}
          </>
        )}
      </Card>

      <Modal
        isOpen={deleteModal.isOpen}
        onClose={() => setDeleteModal({ isOpen: false, user: null })}
        title="Delete User"
        footer={
          <>
            <Button
              variant="outline"
              onClick={() => setDeleteModal({ isOpen: false, user: null })}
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
          Are you sure you want to delete "{deleteModal.user?.email}"? This action cannot be undone.
        </p>
        {deleteModal.user?.id === currentUser?.id && (
          <p className="warning-text">
            ⚠️ You cannot delete your own account.
          </p>
        )}
      </Modal>
    </div>
  );
};

export default UsersList;
