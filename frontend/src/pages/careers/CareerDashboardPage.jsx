import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { ArrowRight, BookOpen, CheckCircle2, Compass, FolderGit2 } from 'lucide-react';
import { api, extractErrorMessage } from '../../services/api';

export function CareerDashboardPage() {
  const [savedCareers, setSavedCareers] = useState([]);
  const [allCareers, setAllCareers] = useState([]);
  const [selectedCareerId, setSelectedCareerId] = useState('');
  const [dash, setDash] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  async function loadDashboard(careerId) {
    setError('');
    try {
      const params = careerId ? { career_id: careerId } : {};
      const { data } = await api.get('/users/me/career-dashboard', { params });
      setDash(data);
      if (!careerId && data.career?.id) {
        setSelectedCareerId(String(data.career.id));
      }
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    api.get('/users/me/careers').then(({ data }) => setSavedCareers(data.items || [])).catch(() => {});
    api.get('/careers').then(({ data }) => setAllCareers(data.items || [])).catch(() => {});
    loadDashboard();
  }, []);

  function handleSwitchCareer(e) {
    const id = e.target.value;
    setSelectedCareerId(id);
    loadDashboard(id);
  }

  if (loading) return <div className="py-16 text-center text-sm text-[#64748B]">Loading career dashboard…</div>;

  const careerOptions = savedCareers.length > 0 ? savedCareers : allCareers;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">Career Progress Dashboard</p>
          <h1 className="mt-1 text-2xl font-extrabold text-[#0B1628]">
            {dash?.career?.title || 'Select a Career'}
          </h1>
          <p className="mt-1 text-sm text-[#475569]">
            Each career maintains its own independent monthly progress in SQLite.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <select
            value={selectedCareerId}
            onChange={handleSwitchCareer}
            className="rounded-xl border border-[#DCE3EC] bg-white px-3.5 py-2 text-sm font-semibold text-[#0B1628]"
          >
            {careerOptions.map((c) => (
              <option key={c.id} value={c.id}>
                {c.title} {c.is_primary ? '(Primary)' : ''}
              </option>
            ))}
          </select>
          {dash?.career && (
            <Link
              to={`/careers/${dash.career.slug}/roadmap`}
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#1D63ED] px-4 py-2 text-xs font-semibold text-white hover:bg-[#1752C9]"
            >
              Open 12-Month Roadmap
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          )}
        </div>
      </div>

      {error && <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3 text-sm text-[#991B1B]">{error}</div>}

      {dash && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="card-surface rounded-2xl p-5">
              <Compass className="h-5 w-5 text-[#1D63ED]" />
              <p className="mt-3 text-3xl font-extrabold text-[#0B1628]">Month {dash.current_month}</p>
              <p className="mt-1 text-xs text-[#64748B]">Current learning month</p>
            </div>
            <div className="card-surface rounded-2xl p-5">
              <BookOpen className="h-5 w-5 text-[#0891B2]" />
              <p className="mt-3 text-3xl font-extrabold text-[#0B1628]">{dash.overall_completion_pct}%</p>
              <p className="mt-1 text-xs text-[#64748B]">
                {dash.completed_tasks}/{dash.total_tasks} tasks ({dash.pending_tasks} pending)
              </p>
            </div>
            <div className="card-surface rounded-2xl p-5">
              <CheckCircle2 className="h-5 w-5 text-[#0891B2]" />
              <p className="mt-3 text-3xl font-extrabold text-[#0B1628]">{dash.completed_months} / 12</p>
              <p className="mt-1 text-xs text-[#64748B]">{dash.pending_months} months remaining</p>
            </div>
            <div className="card-surface rounded-2xl p-5">
              <FolderGit2 className="h-5 w-5 text-[#1D63ED]" />
              <p className="mt-3 text-3xl font-extrabold text-[#0B1628]">
                {dash.projects_completed} / {dash.total_projects}
              </p>
              <p className="mt-1 text-xs text-[#64748B]">Career projects completed</p>
            </div>
          </div>

          {/* Monthly Progress Bar Chart */}
          <div className="card-surface rounded-2xl p-6">
            <h2 className="text-base font-bold text-[#0B1628]">12-Month Progress Breakdown (%)</h2>
            <div className="mt-4 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={dash.monthly_breakdown}>
                  <XAxis dataKey="label" tick={{ fontSize: 12, fill: '#475569' }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 12, fill: '#475569' }} />
                  <Tooltip />
                  <Bar dataKey="progress_pct" fill="#1D63ED" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Skills Acquired vs Remaining & Upcoming Milestones */}
          <div className="grid gap-6 lg:grid-cols-12">
            <div className="card-surface rounded-2xl p-6 lg:col-span-6 space-y-3">
              <h2 className="text-base font-bold text-[#0B1628]">Skills Acquired vs Remaining</h2>
              <div>
                <p className="text-xs font-bold uppercase text-[#0E7490]">Acquired ({dash.skills_acquired.length})</p>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {dash.skills_acquired.length ? (
                    dash.skills_acquired.map((s) => (
                      <span key={s} className="rounded-md bg-[#ECFEFF] border border-[#A5F3FC] px-2.5 py-1 text-xs font-semibold text-[#0E7490]">{s}</span>
                    ))
                  ) : (
                    <span className="text-xs text-[#64748B]">Complete a month to unlock acquired skills.</span>
                  )}
                </div>
              </div>
              <div className="pt-2">
                <p className="text-xs font-bold uppercase text-[#64748B]">Remaining ({dash.skills_remaining.length})</p>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {dash.skills_remaining.slice(0, 14).map((s) => (
                    <span key={s} className="rounded-md bg-[#F1F5F9] px-2.5 py-1 text-xs text-[#334155]">{s}</span>
                  ))}
                </div>
              </div>
            </div>

            <div className="card-surface rounded-2xl p-6 lg:col-span-6">
              <h2 className="text-base font-bold text-[#0B1628]">Upcoming Milestones (Month {dash.current_month})</h2>
              <ul className="mt-3 space-y-2 text-sm text-[#334155]">
                {dash.upcoming_milestones.length ? (
                  dash.upcoming_milestones.map((m) => (
                    <li key={m} className="rounded-xl border border-[#E5EBF2] px-3.5 py-2.5">{m}</li>
                  ))
                ) : (
                  <li className="text-sm text-[#0E7490]">All milestones completed!</li>
                )}
              </ul>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
