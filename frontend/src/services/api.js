import axios from 'axios';

const baseURL = import.meta.env.VITE_API_BASE_URL?.replace(/\/+$/, '') || '';

export const api = axios.create({
  baseURL: baseURL ? `${baseURL}/api` : '/api',
  timeout: 20000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('veltrix_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export function extractErrorMessage(err, fallback = 'Something went wrong. Please try again.') {
  if (err?.response?.data?.detail) {
    const detail = err.response.data.detail;
    return typeof detail === 'string' ? detail : JSON.stringify(detail);
  }
  if (err?.code === 'ERR_NETWORK' || err?.message?.includes('Network Error')) {
    return 'Cannot reach the FastAPI backend (http://localhost:8000). Make sure the Python server is running.';
  }
  return err?.message || fallback;
}
