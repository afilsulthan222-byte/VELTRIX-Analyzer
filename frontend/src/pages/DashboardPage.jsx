import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bar, BarChart, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { ArrowRight, BookOpen, FileText, Target, TrendingUp } from 'lucide-react';
import { api, extractErrorMessage } from '../services/api';

const BAR_COLORS = {
  Found: '#0891B2',
  Unverified: '#1D63ED',
  Missing: '#64748B',
};

export function DashboardPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .get('/dashboard/summary')
      .then((res) => setData(res.data))
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="py-16 text-center text-sm text-[#64748B]">Loading your career overview…</div>;
  }

  if (error) {
    return (
      <div className="rounded-2xl border border-[#FECACA] bg-[#FEF2F2] p-6 text-sm text-[#991B1B]">
        {error}
      </div>
    );
  }

  const chartData = [
    { name: 'Found', count: data.gap_counts?.found || 0 },
    { name: 'Unverified', count: data.gap_counts?.unverified || 0 },
    { name: 'Missing', count: data.gap_counts?.missing || 0 },
  ];

  const roadmapPct =
    data.roadmap_progress?.total > 0
      ? Math.round((data.roadmap_progress.completed / data.roadmap_progress.total) * 100)
      : 0;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">Dashboard</p>
          <h1 className="mt-1 text-2xl font-extrabold text-[#0B1628] sm:text-3xl">
            Welcome back, {data.welcome_name}
          </h1>
          <p className="mt-1 text-sm text-[#475569]">
            Live summary backed by your saved resumes, analyses, and learning roadmap.
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <Link
            to="/resume-builder"
            className="inline-flex items-center gap-1.5 rounded-xl bg-[#1D63ED] px-4 py-2 text-sm font-semibold text-white hover:bg-[#1752C9]"
          >
            Build My Resume
          </Link>
          <Link
            to="/skill-gap"
            className="inline-flex items-center gap-1.5 rounded-xl border border-[#DCE3EC] bg-white px-4 py-2 text-sm font-semibold text-[#0B1628] hover:border-[#1D63ED]"
          >
            Analyse My Skills
          </Link>
        </div>
      </div>

      {/* KPI cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="card-surface rounded-2xl p-5">
          <div className="flex items-center justify-between text-[#1D63ED]">
            <FileText className="h-5 w-5" />
            <span className="text-xs font-semibold text-[#64748B]">Resume</span>
          </div>
          <p className="mt-3 text-3xl font-extrabold text-[#0B1628]">{data.resume_completion_pct}%</p>
          <p className="mt-1 truncate text-xs text-[#64748B]">
            {data.latest_resume_title || 'No resume created yet'}
          </p>
        </div>

        <div className="card-surface rounded-2xl p-5">
          <div className="flex items-center justify-between text-[#0891B2]">
            <Target className="h-5 w-5" />
            <span className="text-xs font-semibold text-[#64748B]">Match Score</span>
          </div>
          <p className="mt-3 text-3xl font-extrabold text-[#0B1628]">
            {data.compatibility_score !== null ? `${data.compatibility_score}%` : '—'}
          </p>
          <p className="mt-1 truncate text-xs text-[#64748B]">
            {data.latest_job_title || 'Run a skill gap analysis'}
          </p>
        </div>

        <div className="card-surface rounded-2xl p-5">
          <div className="flex items-center justify-between text-[#1D63ED]">
            <TrendingUp className="h-5 w-5" />
            <span className="text-xs font-semibold text-[#64748B]">Skills Extracted</span>
          </div>
          <p className="mt-3 text-3xl font-extrabold text-[#0B1628]">
            {data.extracted_skills?.length || 0}
          </p>
          <p className="mt-1 text-xs text-[#64748B]">From your latest resume</p>
        </div>

        <div className="card-surface rounded-2xl p-5">
          <div className="flex items-center justify-between text-[#0891B2]">
            <BookOpen className="h-5 w-5" />
            <span className="text-xs font-semibold text-[#64748B]">Roadmap</span>
          </div>
          <p className="mt-3 text-3xl font-extrabold text-[#0B1628]">{roadmapPct}%</p>
          <p className="mt-1 text-xs text-[#64748B]">
            {data.roadmap_progress.completed} / {data.roadmap_progress.total} weeks done
          </p>
        </div>
      </div>

      {/* Charts & Top Gaps */}
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="card-surface rounded-2xl p-6 lg:col-span-7">
          <h2 className="text-base font-bold text-[#0B1628]">Skill Evidence Breakdown</h2>
          <p className="mt-1 text-xs text-[#64748B]">
            Classification from your most recent job match (never a probability of being hired).
          </p>
          <div className="mt-5 h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <XAxis dataKey="name" tick={{ fontSize: 12, fill: '#475569' }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12, fill: '#475569' }} />
                <Tooltip />
                <Bar dataKey="count" radius={[8, 8, 0, 0]}>
                  {chartData.map((entry) => (
                    <Cell key={entry.name} fill={BAR_COLORS[entry.name]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card-surface rounded-2xl p-6 lg:col-span-5">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-[#0B1628]">Priority Skill Gaps</h2>
            <Link to="/skill-gap" className="text-xs font-semibold text-[#1D63ED] hover:underline">
              View all
            </Link>
          </div>
          {data.top_gaps?.length ? (
            <ul className="mt-4 space-y-2.5">
              {data.top_gaps.map((g) => (
                <li
                  key={g.skill_name}
                  className="flex items-center justify-between rounded-xl border border-[#E5EBF2] px-3.5 py-2.5"
                >
                  <span className="text-sm font-medium text-[#0B1628]">{g.skill_name}</span>
                  <span className="rounded-full bg-[#EFF6FF] px-2.5 py-0.5 text-[11px] font-semibold text-[#1D4ED8]">
                    {g.status}
                  </span>
                </li>
              ))}
            </ul>
          ) : (
            <div className="mt-4 rounded-xl bg-[#F8FAFC] p-5 text-sm text-[#475569]">
              No gaps analysed yet. Create or upload a resume, then run Skill Gap Analyser.
            </div>
          )}
        </div>
      </div>

      {/* Live 12-Phase Project Roadmap Bar */}
      {data.project_roadmap && (
        <div className="card-surface rounded-2xl p-6 flex flex-wrap items-center justify-between gap-4">
          <div className="flex-1 min-w-[220px]">
            <p className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">
              12-Phase Project Roadmap
            </p>
            <p className="mt-1 text-sm font-semibold text-[#0B1628]">
              {data.project_roadmap.completed_tasks} / {data.project_roadmap.total_tasks} tasks completed ({data.project_roadmap.progress_pct}%)
            </p>
            <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-[#E2E8F0]">
              <div
                className="h-full rounded-full bg-gradient-to-r from-[#1D63ED] to-[#06B6D4]"
                style={{ width: `${data.project_roadmap.progress_pct}%` }}
              />
            </div>
          </div>
          <Link
            to="/build-roadmap"
            className="inline-flex items-center gap-1.5 rounded-xl bg-[#0B1628] px-4 py-2 text-xs font-semibold text-white hover:bg-[#12233D]"
          >
            Open 12-Phase Roadmap
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      )}

      {/* Extracted skills + Recent Activity */}
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="card-surface rounded-2xl p-6 lg:col-span-7">
          <h2 className="text-base font-bold text-[#0B1628]">Extracted Skills</h2>
          {data.extracted_skills?.length ? (
            <div className="mt-4 flex flex-wrap gap-2">
              {data.extracted_skills.map((s) => (
                <span
                  key={s}
                  className="rounded-lg border border-[#BFDBFE] bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D4ED8]"
                >
                  {s}
                </span>
              ))}
            </div>
          ) : (
            <p className="mt-3 text-sm text-[#64748B]">
              No skills extracted yet. Add skills in{' '}
              <Link to="/resume-builder" className="font-semibold text-[#1D63ED] hover:underline">
                Resume Builder
              </Link>{' '}
              or upload a file in{' '}
              <Link to="/resume-analyser" className="font-semibold text-[#1D63ED] hover:underline">
                Resume Analyser
              </Link>
              .
            </p>
          )}
        </div>

        <div className="card-surface rounded-2xl p-6 lg:col-span-5">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-[#0B1628]">Recent Activity</h2>
            <Link to="/progress" className="inline-flex items-center gap-1 text-xs font-semibold text-[#1D63ED]">
              Timeline <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
          {data.recent_activities?.length ? (
            <ul className="mt-4 space-y-2.5">
              {data.recent_activities.map((a) => (
                <li key={a.id} className="text-sm text-[#334155]">
                  <span className="font-medium text-[#0B1628]">{a.title}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-3 text-sm text-[#64748B]">Your actions will appear here automatically.</p>
          )}
        </div>
      </div>
    </div>
  );
}
