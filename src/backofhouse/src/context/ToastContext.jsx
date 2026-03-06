import React, { createContext, useContext, useState, useCallback } from 'react';
import Toast from '../components/common/Toast';

const ToastContext = createContext();

export const useToast = () => {
  const c = useContext(ToastContext);
  if (!c) throw new Error('useToast must be used within ToastProvider');
  return c;
};

export const ToastProvider = ({ children }) => {
  const [list, setList] = useState([]);

  const add = useCallback((msg, type = 'info', duration = 3000) => {
    const id = Date.now() + Math.random();
    setList((p) => [...p, { id, message: msg, type, duration }]);
    return id;
  }, []);

  const remove = useCallback((id) => setList((p) => p.filter((t) => t.id !== id)), []);

  const showSuccess = useCallback((m, d) => add(m, 'success', d), [add]);
  const showError = useCallback((m, d) => add(m, 'error', d), [add]);
  const showInfo = useCallback((m, d) => add(m, 'info', d), [add]);

  return (
    <ToastContext.Provider value={{ showToast: add, showSuccess, showError, showInfo }}>
      {children}
      <div className="toast-container">
        {list.map((t) => (
          <Toast
            key={t.id}
            message={t.message}
            type={t.type}
            duration={t.duration}
            onClose={() => remove(t.id)}
          />
        ))}
      </div>
    </ToastContext.Provider>
  );
};
