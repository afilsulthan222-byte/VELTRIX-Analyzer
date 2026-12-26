import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { AlertCircle, ShieldCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { extractErrorMessage } from '../services/api';
import { VeltrixLogo } from '../components/VeltrixLogo';

export function LoginPage() {
  const { login, backendStatus } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await login(email, password);
      navigate(location.state?.from || '/dashboard', { replace: true });
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section className="flex min-h-[calc(100vh-140px)] items-center justify-center bg-[#F4F6F9] px-4 py-12">
      <div className="card-surface w-full max-w-md rounded-2xl p-8">
        <Link to="/" className="inline-block">
          <VeltrixLogo tone="dark" />
        </Link>
        <h1 className="mt-5 text-2xl font-extrabold text-[#0B1628]">Sign in to VELTRIX</h1>
        <p className="mt-1 text-sm text-[#475569]">Access your resumes, skill gaps, roadmap, and VELA.</p>

        {!backendStatus.reachable && (
          <div className="mt-4 flex items-start gap-2 rounded-xl border border-[#FDE68A] bg-[#FFFBEB] p-3 text-xs text-[#92400E]">
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
            <span>
              FastAPI backend is not reachable at <code>localhost:8000</code>. Start the Python
              server to sign in — zero fake authentication is used.
            </span>
          </div>
        )}

        {error && (
          <div className="mt-4 rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3 text-xs text-[#991B1B]">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label className="block text-xs font-semibold text-[#334155]">Email address</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="student@college.edu"
              className="mt-1.5 w-full rounded-xl border border-[#DCE3EC] px-3.5 py-2.5 text-sm outline-none focus:border-[#1D63ED]"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-[#334155]">Password</label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              className="mt-1.5 w-full rounded-xl border border-[#DCE3EC] px-3.5 py-2.5 text-sm outline-none focus:border-[#1D63ED]"
            />
          </div>
          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-xl bg-[#1D63ED] py-2.5 text-sm font-semibold text-white hover:bg-[#1752C9] disabled:opacity-60 cursor-pointer"
          >
            {submitting ? 'Signing in…' : 'Login'}
          </button>
        </form>

        <p className="mt-5 text-center text-xs text-[#64748B]">
          New to VELTRIX?{' '}
          <Link to="/register" className="font-semibold text-[#1D63ED] hover:underline">
            Create an account
          </Link>
        </p>
      </div>
    </section>
  );
}

export function RegisterPage() {
  const { register, backendStatus } = useAuth();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [consent, setConsent] = useState(false);
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    if (!consent) {
      setError('Please give consent to store your profile and resume data before continuing.');
      return;
    }
    setSubmitting(true);
    try {
      await register(fullName, email, password, consent);
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section className="flex min-h-[calc(100vh-140px)] items-center justify-center bg-[#F4F6F9] px-4 py-12">
      <div className="card-surface w-full max-w-md rounded-2xl p-8">
        <Link to="/" className="inline-block">
          <VeltrixLogo tone="dark" />
        </Link>
        <h1 className="mt-5 text-2xl font-extrabold text-[#0B1628]">Create your account</h1>
        <p className="mt-1 text-sm text-[#475569]">Build an evidence-backed resume and roadmap.</p>

        {!backendStatus.reachable && (
          <div className="mt-4 flex items-start gap-2 rounded-xl border border-[#FDE68A] bg-[#FFFBEB] p-3 text-xs text-[#92400E]">
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
            <span>
              FastAPI backend is not reachable at <code>localhost:8000</code>. Start the Python
              server to register — zero fake accounts are created.
            </span>
          </div>
        )}

        {error && (
          <div className="mt-4 rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3 text-xs text-[#991B1B]">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label className="block text-xs font-semibold text-[#334155]">Full name</label>
            <input
              type="text"
              required
              minLength={2}
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              placeholder="Aarav Sharma"
              className="mt-1.5 w-full rounded-xl border border-[#DCE3EC] px-3.5 py-2.5 text-sm outline-none focus:border-[#1D63ED]"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-[#334155]">Email address</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="student@college.edu"
              className="mt-1.5 w-full rounded-xl border border-[#DCE3EC] px-3.5 py-2.5 text-sm outline-none focus:border-[#1D63ED]"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-[#334155]">Password (min 8 chars)</label>
            <input
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Choose a strong password"
              className="mt-1.5 w-full rounded-xl border border-[#DCE3EC] px-3.5 py-2.5 text-sm outline-none focus:border-[#1D63ED]"
            />
          </div>

          <label className="flex items-start gap-2.5 rounded-xl border border-[#DCE3EC] bg-[#F8FAFC] p-3 text-xs text-[#334155] cursor-pointer">
            <input
              type="checkbox"
              checked={consent}
              onChange={(e) => setConsent(e.target.checked)}
              className="mt-0.5 accent-[#1D63ED]"
            />
            <span>
              I consent to VELTRIX securely storing my personal details, resume content, and
              analysis history. I can permanently delete my data anytime from Profile & Privacy.
            </span>
          </label>

          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-xl bg-[#1D63ED] py-2.5 text-sm font-semibold text-white hover:bg-[#1752C9] disabled:opacity-60 cursor-pointer"
          >
            {submitting ? 'Creating account…' : 'Create Account'}
          </button>
        </form>

        <div className="mt-4 flex items-center justify-center gap-1.5 text-[11px] text-[#64748B]">
          <ShieldCheck className="h-3.5 w-3.5 text-[#0891B2]" />
          Passwords are hashed • Data stays isolated per user
        </div>
        <p className="mt-4 text-center text-xs text-[#64748B]">
          Already registered?{' '}
          <Link to="/login" className="font-semibold text-[#1D63ED] hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </section>
  );
}
