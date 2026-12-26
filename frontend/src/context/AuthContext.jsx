import { createContext, useContext, useEffect, useState } from 'react';
import { api } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [backendStatus, setBackendStatus] = useState({ reachable: false, aiMode: 'checking' });

  useEffect(() => {
    async function bootstrap() {
      try {
        const { data } = await api.get('/health');
        setBackendStatus({ reachable: true, aiMode: data.ai_mode || 'deterministic_fallback' });
      } catch {
        setBackendStatus({ reachable: false, aiMode: 'offline' });
      }

      const token = localStorage.getItem('veltrix_token');
      if (token) {
        try {
          const { data } = await api.get('/auth/me');
          setUser(data);
        } catch {
          localStorage.removeItem('veltrix_token');
          setUser(null);
        }
      }
      setLoading(false);
    }
    bootstrap();
  }, []);

  async function login(email, password) {
    const { data } = await api.post('/auth/login', { email, password });
    localStorage.setItem('veltrix_token', data.access_token);
    setUser(data.user);
    return data.user;
  }

  async function register(full_name, email, password, consent_given) {
    const { data } = await api.post('/auth/register', {
      full_name,
      email,
      password,
      consent_given,
    });
    localStorage.setItem('veltrix_token', data.access_token);
    setUser(data.user);
    return data.user;
  }

  function logout() {
    localStorage.removeItem('veltrix_token');
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ user, setUser, loading, backendStatus, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
