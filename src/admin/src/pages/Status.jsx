import React, { useState, useEffect } from 'react';
import Card from '../components/common/Card';
import './Status.css';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const Status = () => {
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;
    async function fetchHealth() {
      try {
        const res = await fetch(`${API_BASE}/health`);
        const data = await res.json();
        if (!cancelled) setHealth(data);
      } catch (e) {
        if (!cancelled) setError(e.message || 'Failed to reach API');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    fetchHealth();
    return () => { cancelled = true; };
  }, []);

  if (loading) return <div className="status-page">Loading...</div>;
  if (error) {
    return (
      <div className="status-page">
        <Card title="System status">
          <p><strong>API:</strong> <span className="status-error">Error</span> — {error}</p>
          <p>Check that the backend is running at {API_BASE}</p>
        </Card>
      </div>
    );
  }

  const apiOk = health?.status === 'healthy' || health?.status === 'degraded';
  const dbOk = health?.database === 'ok';

  return (
    <div className="status-page">
      <h1 className="page-title">System status</h1>
      <Card title="Backend">
        <ul className="status-list">
          <li><strong>API:</strong> <span className={apiOk ? 'status-ok' : 'status-error'}>{health?.status ?? 'unknown'}</span></li>
          <li><strong>Database:</strong> <span className={dbOk ? 'status-ok' : 'status-error'}>{health?.database ?? 'unknown'}</span></li>
        </ul>
        <p className="status-url">Backend: {API_BASE}</p>
      </Card>
    </div>
  );
};

export default Status;
