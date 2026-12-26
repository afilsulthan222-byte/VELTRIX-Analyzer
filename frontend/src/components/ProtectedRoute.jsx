import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center bg-[#F4F6F9]">
        <div className="flex items-center gap-3 rounded-xl border border-[#DCE3EC] bg-white px-5 py-3 text-sm font-medium text-[#475569]">
          <span className="h-4 w-4 animate-spin rounded-full border-2 border-[#1D63ED] border-t-transparent" />
          Checking session…
        </div>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  return children;
}
