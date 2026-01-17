import React from 'react';
import './Loading.css';

const Loading = ({ size = 'medium', fullScreen = false, message }) => {
  const containerClass = fullScreen ? 'loading-fullscreen' : 'loading-container';

  return (
    <div className={containerClass}>
      <div className={`spinner spinner-${size}`}></div>
      {message && <div className="loading-message">{message}</div>}
    </div>
  );
};

export default Loading;
