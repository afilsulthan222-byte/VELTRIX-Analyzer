import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Save, Trash2 } from 'lucide-react';
import { api, extractErrorMessage } from '../services/api';
import { useAuth } from '../context/AuthContext';

export function ProfilePage() {
  const { logout } = useAuth();
  const navigate = useNavigate();
  const [profile, setProfile] = useState({
    headline: '',
    college: '',
    degree: '',
    graduation_year: '',
    location: '',
    target_role: '',
    bio: '',
  });
  const [savedMsg, setSavedMsg] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/profile').then(({ data }) => setProfile(data)).catch((err) => setError(extractErrorMessage(err)));
  }, []);

  async function handleSave(e) {
    e.preventDefault();
    setSavedMsg('');
    setError('');
    try {
      await api.put('/profile', {
        headline: profile.headline || '',
        college: profile.college || '',
        degree: profile.degree || '',
        graduation_year: profile.graduation_year || '',
        location: profile.location || '',
        target_role: profile.target_role || '',
        bio: profile.bio || '',
      });
      setSavedMsg('Profile saved.');
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  async function handleDeleteAccount() {
    if (!window.confirm('Permanently delete your account, resumes, uploads, and analysis history? This cannot be undone.')) {
      return;
    }
    try {
      await api.delete('/auth/account');
      // Navigate to landing page first so ProtectedRoute does not redirect to /login
      navigate('/', { replace: true });
      setTimeout(() => logout(), 0);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <p className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">Profile & Privacy</p>
        <h1 className="mt-1 text-2xl font-extrabold text-[#0B1628]">Manage Your Account</h1>
      </div>

      {savedMsg && <div className="rounded-xl border border-[#A5F3FC] bg-[#ECFEFF] p-3 text-sm text-[#0E7490]">{savedMsg}</div>}
      {error && <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3 text-sm text-[#991B1B]">{error}</div>}

      <form onSubmit={handleSave} className="card-surface rounded-2xl p-6 space-y-4">
        <div className="grid gap-4 sm:grid-cols-2">
          {[
            ['headline', 'Headline'],
            ['target_role', 'Target Role'],
            ['college', 'College / University'],
            ['degree', 'Degree & Branch'],
            ['graduation_year', 'Graduation Year'],
            ['location', 'Location'],
          ].map(([key, label]) => (
            <div key={key}>
              <label className="block text-xs font-semibold text-[#334155]">{label}</label>
              <input
                value={profile[key] || ''}
                onChange={(e) => setProfile({ ...profile, [key]: e.target.value })}
                className="mt-1 w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
              />
            </div>
          ))}
        </div>
        <div>
          <label className="block text-xs font-semibold text-[#334155]">Short Bio</label>
          <textarea
            rows={3}
            value={profile.bio || ''}
            onChange={(e) => setProfile({ ...profile, bio: e.target.value })}
            className="mt-1 w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
          />
        </div>
        <button
          type="submit"
          className="inline-flex items-center gap-2 rounded-xl bg-[#1D63ED] px-5 py-2.5 text-sm font-semibold text-white hover:bg-[#1752C9] cursor-pointer"
        >
          <Save className="h-4 w-4" />
          Save Profile
        </button>
      </form>

      <div className="rounded-2xl border border-[#FECACA] bg-[#FEF2F2] p-6">
        <h2 className="text-base font-bold text-[#991B1B]">Delete Account & All Personal Data</h2>
        <p className="mt-1 text-xs text-[#7F1D1D]">
          Permanently removes your user record, profile, uploaded PDF/DOCX files, resumes, skill gap
          analyses, roadmaps, and chat history.
        </p>
        <button
          type="button"
          onClick={handleDeleteAccount}
          className="mt-4 inline-flex items-center gap-2 rounded-xl bg-[#DC2626] px-4 py-2 text-xs font-semibold text-white hover:bg-[#B91C1C] cursor-pointer"
        >
          <Trash2 className="h-4 w-4" />
          Permanently Delete My Data
        </button>
      </div>
    </div>
  );
}
