import React from 'react';
import './Input.css';

const Input = ({
  label,
  error,
  helperText,
  required,
  className = '',
  ...props
}) => {
  const inputId = props.id || `input-${Math.random().toString(36).substr(2, 9)}`;
  const inputClass = `form-input ${error ? 'error' : ''} ${className}`.trim();

  return (
    <div className="form-group">
      {label && (
        <label htmlFor={inputId} className="form-label">
          {label}
          {required && <span className="required">*</span>}
        </label>
      )}
      {props.type === 'textarea' || props.as === 'textarea' ? (
        <textarea
          id={inputId}
          className={inputClass}
          rows={props.rows || 4}
          {...(props.type === 'textarea' ? { ...props, type: undefined } : props)}
        />
      ) : (
        <input
          id={inputId}
          className={inputClass}
          {...props}
        />
      )}
      {error && <div className="error-message">{error}</div>}
      {helperText && !error && <div className="helper-text">{helperText}</div>}
    </div>
  );
};

export default Input;
