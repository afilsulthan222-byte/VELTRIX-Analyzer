import { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  BookOpen,
  Briefcase,
  Calculator,
  Compass,
  FileSearch,
  FileText,
  GitCompareArrows,
  LayoutDashboard,
  LogOut,
  Menu,
  Target,
  TrendingUp,
  User,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { VeltrixLogo } from '../components/VeltrixLogo';
import { useVela } from '../context/VelaContext';

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/careers', label: 'Explore Careers (20)', icon: Compass },
  { to: '/career-dashboard', label: 'Career Dashboard', icon: TrendingUp },
  { to: '/careers/compare', label: 'Compare Careers', icon: GitCompareArrows },
  { to: '/scoring', label: 'Universal Scoring', icon: Calculator },
  { to: '/resume-builder', label: 'Resume Builder', icon: FileText },
  { to: '/resume-analyser', label: 'Resume Analyser', icon: FileSearch },
  { to: '/jobs', label: 'Job Discovery', icon: Briefcase },
  { to: '/skill-gap', label: 'Skill Gap Analyser', icon: Target },
  { to: '/roadmap', label: 'Learning Roadmap', icon: BookOpen },
  { to: '/build-roadmap', label: '12-Phase Roadmap', icon: TrendingUp },
  { to: '/progress', label: 'Career Progress', icon: TrendingUp },
  { to: '/profile', label: 'Profile & Privacy', icon: User },
];

export function AppLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { openVela } = useVela();
  const { user, logout, backendStatus } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate('/');
  }

  const sidebarContent = (
    <div className="flex h-full flex-col bg-white border-r border-[#E5EBF2]">
      <div className="flex h-[72px] items-center justify-between border-b border-[#E5EBF2] px-5">
        <NavLink to="/" onClick={() => setSidebarOpen(false)}>
          <VeltrixLogo tone="dark" />
        </NavLink>
        <button
          type="button"
          className="lg:hidden rounded-lg p-1 text-[#475569] hover:bg-[#F4F6F9]"
          onClick={() => setSidebarOpen(false)}
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            onClick={() => setSidebarOpen(false)}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition ${
                isActive
                  ? 'bg-[#EFF6FF] text-[#1D63ED] font-semibold'
                  : 'text-[#475569] hover:bg-[#F4F6F9] hover:text-[#0B1628]'
              }`
            }
          >
            <Icon className="h-4 w-4 shrink-0" />
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="border-t border-[#E5EBF2] p-4 space-y-3">
        <div className="rounded-xl bg-[#F4F6F9] px-3 py-2 text-[11px] text-[#475569]">
          <p className="font-semibold text-[#0B1628]">Backend Status</p>
          <p className="mt-0.5 flex items-center gap-1.5">
            <span
              className={`h-2 w-2 rounded-full ${
                backendStatus.reachable ? 'bg-[#0891B2]' : 'bg-[#F59E0B]'
              }`}
            />
            {backendStatus.reachable
              ? backendStatus.aiMode === 'deterministic_fallback'
                ? 'Connected (Offline Fallback)'
                : backendStatus.aiMode
              : 'API unreachable (start FastAPI)'}
          </p>
        </div>

        <div className="flex items-center justify-between gap-2">
          <div className="min-w-0">
            <p className="truncate text-sm font-semibold text-[#0B1628]">{user?.full_name}</p>
            <p className="truncate text-xs text-[#64748B]">{user?.email}</p>
          </div>
          <button
            type="button"
            title="Sign out"
            onClick={handleLogout}
            className="rounded-lg border border-[#DCE3EC] p-2 text-[#475569] hover:border-[#DC2626] hover:text-[#DC2626] cursor-pointer"
          >
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen bg-[#F4F6F9] text-[#0B1628]">
      {/* Desktop sidebar */}
      <aside className="hidden lg:fixed lg:inset-y-0 lg:left-0 lg:block lg:w-64">
        {sidebarContent}
      </aside>

      {/* Mobile drawer */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-64 max-w-[82vw] h-full shadow-2xl">{sidebarContent}</div>
          <button
            type="button"
            aria-label="Close sidebar"
            className="flex-1 bg-[#0B1628]/40"
            onClick={() => setSidebarOpen(false)}
          />
        </div>
      )}

      <div className="flex flex-1 flex-col lg:pl-64">
        <header className="sticky top-0 z-30 flex h-[64px] items-center justify-between border-b border-[#E5EBF2] bg-white/90 px-4 backdrop-blur sm:px-6 lg:px-8">
          <button
            type="button"
            onClick={() => setSidebarOpen(true)}
            className="inline-flex items-center gap-2 rounded-lg border border-[#DCE3EC] px-3 py-1.5 text-sm font-medium lg:hidden"
          >
            <Menu className="h-4 w-4" />
            Menu
          </button>
          <p className="hidden text-xs font-medium text-[#64748B] sm:block">
            Beyond Resumes. Towards Real Potential.
          </p>
          <button
            type="button"
            onClick={openVela}
            className="rounded-lg bg-[#EFF6FF] px-3 py-1.5 text-xs font-semibold text-[#1D63ED] hover:bg-[#DBEAFE] cursor-pointer"
          >
            Open VELA Companion
          </button>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8">
          <div className="mx-auto max-w-6xl">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}
