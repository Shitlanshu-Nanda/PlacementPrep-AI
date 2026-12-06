import React, { createContext, useState, useEffect } from 'react';

export const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(() => localStorage.getItem('placementprep_token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const initializeAuth = async () => {
      const savedToken = localStorage.getItem('placementprep_token');
      if (savedToken) {
        try {
          const res = await fetch('/api/v1/auth/me', {
            headers: { Authorization: `Bearer ${savedToken}` },
          });
          if (res.ok) {
            const userData = await res.json();
            setUser(userData);
          } else {
            // Token expired or invalid — clear storage
            localStorage.removeItem('placementprep_token');
            localStorage.removeItem('placementprep_refresh_token');
            setToken(null);
          }
        } catch (err) {
          console.error('Failed to restore session:', err);
        }
      }
      setLoading(false);
    };

    initializeAuth();
  }, []);

  /**
   * login(accessToken, refreshToken, userData)
   * Stores both tokens and sets user state.
   */
  const login = (accessToken, refreshToken, userData) => {
    localStorage.setItem('placementprep_token', accessToken);
    if (refreshToken) {
      localStorage.setItem('placementprep_refresh_token', refreshToken);
    }
    setToken(accessToken);
    setUser(userData);
  };

  const logout = () => {
    localStorage.removeItem('placementprep_token');
    localStorage.removeItem('placementprep_refresh_token');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{ user, token, login, logout, loading, isAuthenticated: !!token && !!user }}
    >
      {children}
    </AuthContext.Provider>
  );
};
