import React, { useState, useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import './Sidebar.css';

const SIDEBAR_MOBILE_BREAKPOINT = 768;

const Sidebar = ({ isOpen, onClose }) => {
  const location = useLocation();
  const [isMobileViewport, setIsMobileViewport] = useState(false);

  useEffect(() => {
    const check = () => setIsMobileViewport(window.innerWidth <= SIDEBAR_MOBILE_BREAKPOINT);
    check();
    window.addEventListener('resize', check);
    return () => window.removeEventListener('resize', check);
  }, []);

  const menuItems = [
    { path: '/dashboard', label: 'Dashboard', icon: '📊' },
    { path: '/products', label: 'Products', icon: '📦' },
    { path: '/categories', label: 'Categories', icon: '📁' },
    { path: '/orders', label: 'Orders', icon: '🛒' },
    { path: '/discounts', label: 'Discounts', icon: '🎫' },
    { path: '/tables', label: 'Tables', icon: '🪑' },
    { path: '/backofhouse', label: 'BOH', icon: '📋' },
    { path: '/payments', label: 'Payments', icon: '💳' },
    { path: '/reports', label: 'Reports', icon: '📈' },
    { path: '/users', label: 'Users', icon: '👥' },
    { path: '/ui-labels', label: 'UI Labels', icon: '🏷️' },
    { path: '/status', label: 'System status', icon: '❤️' },
    { path: '/settings', label: 'Store Settings', icon: '⚙️' },
  ];

  return (
    <>
      {isOpen && isMobileViewport && <div className="sidebar-overlay" onClick={onClose} aria-hidden="true" />}
      <aside className={`sidebar ${isOpen ? 'sidebar-open' : ''}`}>
        <nav className="sidebar-nav">
          {menuItems.map((item) => {
            // Check if current path matches or starts with the menu item path
            const isActive = location.pathname === item.path || 
              (item.path !== '/dashboard' && location.pathname.startsWith(item.path + '/'));
            
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`sidebar-link ${isActive ? 'active' : ''}`}
                onClick={onClose}
              >
                <span className="sidebar-icon">{item.icon}</span>
                <span className="sidebar-label">{item.label}</span>
              </Link>
            );
          })}
        </nav>
      </aside>
    </>
  );
};

export default Sidebar;
