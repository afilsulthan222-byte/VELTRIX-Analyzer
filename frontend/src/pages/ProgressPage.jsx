import { useEffect, useState } from 'react';
import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api, extractErrorMessage } from '../services/api';

export function ProgressPage() {
  const [data, setData] = useState(null);
  const [title, setTitle] = useState('');
  const [detail, setDetail] = useState('');
  const [error, setError] = useState('');

  async function load() {
    try {
      const res = await api.get('/progress');
      setData(res.data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function handleLog(e) {
    e.preventDefault();
    try {
      await api.post('/progress', { event_type: 'skill_learned', title, detail });
      setTitle('');
      setDetail('');
      load();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  if (!data) {
    return <div className="py-12 text-center text-sm text-[#64748B]">Loading progress…</div>;
  }

  return (
    <div className="space-y-6">
      <div>
        <p className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">Career Progress</p>
        <h1 className="mt-1 text-2xl font-extrabold text-[#0B1628]">Track Your Growth Over Time</h1>
      </div>

      {error && (
        <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3 text-xs text-[#991B1B]">
          {error}
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="card-surface rounded-2xl p-5">
          <p className="text-xs font-semibold text-[#64748B]">Roadmap Steps Done</p>
          <p className="mt-2 text-3xl font-extrabold text-[#0B1628]">
            {data.summary.completed_roadmap_steps} / {data.summary.total_roadmap_steps}
          </p>
        </div>
        <div className="card-surface rounded-2xl p-5">
          <p className="text-xs font-semibold text-[#64748B]">Skill Checks Completed</p>
          <p className="mt-2 text-3xl font-extrabold text-[#0B1628]">
            {data.summary.assessments_completed}
          </p>
        </div>
        <div className="card-surface rounded-2xl p-5">
          <p className="text-xs font-semibold text-[#64748B]">Job Analyses Run</p>
          <p className="mt-2 text-3xl font-extrabold text-[#0B1628]">
            {data.summary.analyses_run}
          </p>
        </div>
      </div>

      {data.readiness_history?.length > 0 && (
        <div className="card-surface rounded-2xl p-6">
          <h2 className="text-base font-bold text-[#0B1628]">Skill Coverage Score History</h2>
          <div className="mt-4 h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data.readiness_history}>
                <XAxis dataKey="date" tick={{ fontSize: 12, fill: '#475569' }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12, fill: '#475569' }} />
                <Tooltip />
                <Line type="monotone" dataKey="score" stroke="#1D63ED" strokeWidth={2.5} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      <form onSubmit={handleLog} className="card-surface rounded-2xl p-6 space-y-3">
        <h2 className="text-base font-bold text-[#0B1628]">Log a Learning Milestone</h2>
        <div className="grid gap-3 sm:grid-cols-2">
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
            placeholder="What did you learn or build?"
            className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
          />
          <input
            value={detail}
            onChange={(e) => setDetail(e.target.value)}
            placeholder="Short note (optional)"
            className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
          />
        </div>
        <button
          type="submit"
          className="rounded-xl bg-[#1D63ED] px-4 py-2 text-sm font-semibold text-white hover:bg-[#1752C9] cursor-pointer"
        >
          Add Milestone
        </button>
      </form>

      <div className="card-surface rounded-2xl p-6">
        <h2 className="text-base font-bold text-[#0B1628]">Personal Learning History</h2>
        {data.timeline?.length ? (
          <ul className="mt-4 divide-y divide-[#E5EBF2]">
            {data.timeline.map((t) => (
              <li key={t.id} className="py-3 flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p className="text-sm font-semibold text-[#0B1628]">{t.title}</p>
                  {t.detail && <p className="text-xs text-[#64748B]">{t.detail}</p>}
                </div>
                <span className="rounded-full bg-[#F1F5F9] px-2.5 py-0.5 text-[10px] font-semibold uppercase text-[#475569]">
                  {t.event_type.replace('_', ' ')}
                </span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-3 text-sm text-[#64748B]">No events logged yet.</p>
        )}
      </div>
    </div>
  );
}
