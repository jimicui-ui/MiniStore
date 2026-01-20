import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import './Sidebar.css';

const menu = [
  { path: '/pos', label: 'POS', icon: '🛒' },
  { path: '/pending-orders', label: 'Pending Orders', icon: '📌' },
  { path: '/orders', label: 'Orders', icon: '📋' },
  { path: '/settings', label: 'Settings', icon: '⚙️' },
];

const Sidebar = ({ isOpen, onClose }) => {
  const loc = useLocation();

  return (
    <>
      {isOpen && <div className="sidebar-overlay" onClick={onClose} aria-hidden="true" />}
      <aside className={`sidebar ${isOpen ? 'sidebar-open' : ''}`}>
        <nav className="sidebar-nav">
          {menu.map(({ path, label, icon }) => {
            const active = loc.pathname === path || (path !== '/pos' && loc.pathname.startsWith(path + '/'));
            return (
              <Link key={path} to={path} className={`sidebar-link ${active ? 'active' : ''}`} onClick={onClose}>
                <span className="sidebar-icon">{icon}</span>
                <span className="sidebar-label">{label}</span>
              </Link>
            );
          })}
        </nav>
      </aside>
    </>
  );
};

export default Sidebar;
