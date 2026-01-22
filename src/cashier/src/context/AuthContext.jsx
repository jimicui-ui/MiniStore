import React, { createContext, useContext, useState, useEffect, useRef } from 'react';
import { authService } from '../services/auth';
import { checkAndUpdateSessionActivity } from '../services/api';

const AuthContext = createContext();

export const useAuth = () => {
  const c = useContext(AuthContext);
  if (!c) throw new Error('useAuth must be used within AuthProvider');
  return c;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [roles, setRoles] = useState([]);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token) loadUser();
    else setIsLoading(false);
  }, []);

  const loadUser = async () => {
    try {
      const [u, r] = await Promise.all([authService.getCurrentUser(), authService.getRoles().catch(() => null)]);
      setUser(u);
      setRoles(Array.isArray(r) ? r : (r?.roles ?? r?.data ?? []) || []);
      setIsAuthenticated(true);
    } catch (e) {
      if (e.response?.status === 401) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        sessionStorage.removeItem('session_last_activity');
      }
      setUser(null);
      setRoles([]);
      setIsAuthenticated(false);
    } finally {
      setIsLoading(false);
    }
  };

  const login = async (email, password) => {
    const r = await authService.login(email, password);
    setUser(r.user);
    setIsAuthenticated(true);
    checkAndUpdateSessionActivity({}); // seed 24 hour session window
    return r;
  };

  const logout = async () => {
    await authService.logout();
    setUser(null);
    setIsAuthenticated(false);
  };

  // On any user activity, refresh session last-activity (throttled). If already past 24 hours, redirect to login.
  const activityThrottleRef = useRef(0);
  useEffect(() => {
    if (!isAuthenticated) return;
    const THROTTLE_MS = 60 * 1000; // at most once per minute
    const onActivity = () => {
      const now = Date.now();
      if (now - activityThrottleRef.current < THROTTLE_MS) return;
      activityThrottleRef.current = now;
      checkAndUpdateSessionActivity({});
    };
    const events = ['mousemove', 'keydown', 'click', 'touchstart', 'scroll'];
    events.forEach((e) => window.addEventListener(e, onActivity));
    return () => events.forEach((e) => window.removeEventListener(e, onActivity));
  }, [isAuthenticated]);

  return (
    <AuthContext.Provider value={{ user, roles, isAuthenticated, isLoading, login, logout, loadUser }}>
      {children}
    </AuthContext.Provider>
  );
};
