import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Circle,
  ExternalLink,
  FolderGit2,
} from 'lucide-react';
import { api, extractErrorMessage } from '../../services/api';
import { useAuth } from '../../context/AuthContext';

export function CareerRoadmap12Page() {
  const { slug } = useParams();
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [expandedMonth, setExpandedMonth] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  async function loadRoadmap() {
    setError('');
    try {
      const res = await api.get(`/careers/${slug}/roadmap`);
      setData(res.data);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    setLoading(true);
    loadRoadmap();
  }, [slug]);

  async function handleToggleTask(monthId, taskId, isCompleted) {
    if (!user) {
      setError('Please sign in to save your monthly task progress to your account.');
      return;
    }
    setError('');
    try {
      await api.put(`/users/me/career-progress/tasks/${taskId}`, {
        career_id: data.career.id,
        month_id: monthId,
        is_completed: isCompleted,
      });
      await loadRoadmap();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  if (loading) return <div className="py-16 text-center text-sm text-[#64748B]">Loading 12-month roadmap…</div>;
  if (!data) {
    return (
      <div className="mx-auto max-w-4xl p-6">
        <div className="rounded-2xl border border-[#FECACA] bg-[#FEF2F2] p-6 text-sm text-[#991B1B]">{error}</div>
      </div>
    );
  }

  return (
    <section className="bg-[#F4F6F9] py-10 min-h-[calc(100vh-140px)]">
      <div className="mx-auto max-w-5xl px-4 sm:px-6 lg:px-8 space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <Link to={`/careers/${slug}`} className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#1D63ED] hover:underline">
            <ArrowLeft className="h-3.5 w-3.5" />
            Back to {data.career.title} Overview
          </Link>
          <div className="flex gap-2">
            <Link to={`/careers/${slug}/projects`} className="rounded-lg border border-[#DCE3EC] bg-white px-3 py-1.5 text-xs font-semibold text-[#0B1628] hover:border-[#1D63ED]">
              Projects
            </Link>
            <Link to="/career-dashboard" className="rounded-lg bg-[#0B1628] px-3 py-1.5 text-xs font-semibold text-white">
              Career Dashboard
            </Link>
          </div>
        </div>

        {/* Summary card */}
        <div className="card-surface rounded-2xl p-6 sm:p-8">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-[#0891B2]">
                12-Month Personalized Curriculum
              </span>
              <h1 className="mt-1 text-3xl font-extrabold text-[#0B1628]">
                {data.career.title} Roadmap
              </h1>
              <p className="mt-1 text-sm text-[#475569]">
                Click any month to expand topics, tools, exercises, resources, and check off tasks.
              </p>
            </div>
            <div className="text-left sm:text-right">
              <p className="text-xs font-semibold uppercase text-[#64748B]">Overall Progress</p>
              <p className="text-3xl font-extrabold text-[#0B1628] tabular-nums">
                {data.overall_progress_pct}%
              </p>
              <p className="text-xs text-[#64748B]">
                {data.completed_tasks}/{data.total_tasks} tasks • {data.completed_months}/{data.total_months} months
              </p>
            </div>
          </div>
          <div className="mt-4 h-2.5 w-full overflow-hidden rounded-full bg-[#E2E8F0]">
            <div
              className="h-full rounded-full bg-gradient-to-r from-[#1D63ED] to-[#06B6D4] transition-all duration-300"
              style={{ width: `${data.overall_progress_pct}%` }}
            />
          </div>
        </div>

        {error && (
          <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3.5 text-sm text-[#991B1B]">
            {error}
          </div>
        )}

        {/* Month 1 to 12 Accordions */}
        <div className="space-y-3">
          {data.months.map((m) => {
            const isOpen = expandedMonth === m.month_number;
            const isDone = m.total_tasks > 0 && m.completed_tasks === m.total_tasks;

            return (
              <div
                key={m.id}
                className={`card-surface rounded-2xl overflow-hidden transition ${
                  isOpen ? 'ring-1 ring-[#1D63ED]/30' : ''
                }`}
              >
                <button
                  type="button"
                  onClick={() => setExpandedMonth(isOpen ? 0 : m.month_number)}
                  className="flex w-full items-center justify-between gap-4 px-5 py-4 text-left hover:bg-[#F8FAFC] cursor-pointer"
                >
                  <div className="flex items-center gap-3.5 min-w-0">
                    <span
                      className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl text-xs font-extrabold ${
                        isDone
                          ? 'bg-[#0891B2] text-white'
                          : m.completed_tasks > 0
                          ? 'bg-[#1D63ED] text-white'
                          : 'bg-[#EFF6FF] text-[#1D63ED]'
                      }`}
                    >
                      M{m.month_number}
                    </span>
                    <div className="min-w-0">
                      <p className="text-sm font-bold text-[#0B1628] truncate">
                        Month {m.month_number}: {m.title}
                      </p>
                      <p className="text-xs text-[#64748B]">
                        {m.completed_tasks}/{m.total_tasks} tasks completed ({m.progress_pct}%)
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3 shrink-0">
                    <div className="hidden sm:block w-24 h-1.5 rounded-full bg-[#E2E8F0] overflow-hidden">
                      <div className="h-full bg-[#0891B2]" style={{ width: `${m.progress_pct}%` }} />
                    </div>
                    {isOpen ? (
                      <ChevronUp className="h-5 w-5 text-[#64748B]" />
                    ) : (
                      <ChevronDown className="h-5 w-5 text-[#64748B]" />
                    )}
                  </div>
                </button>

                {isOpen && (
                  <div className="border-t border-[#E5EBF2] bg-white p-5 sm:p-6 space-y-5">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <p className="text-sm text-[#475569] max-w-2xl">{m.description}</p>
                      <Link
                        to={`/careers/${slug}/months/${m.month_number}`}
                        className="text-xs font-semibold text-[#1D63ED] hover:underline"
                      >
                        Open full month page →
                      </Link>
                    </div>

                    {/* Tasks checklist */}
                    <div>
                      <h3 className="text-xs font-bold uppercase tracking-wider text-[#64748B] mb-2">
                        Monthly Completion Checklist
                      </h3>
                      <div className="space-y-2">
                        {m.tasks.map((tk) => (
                          <label
                            key={tk.id}
                            className={`flex items-start gap-3 rounded-xl border p-3 transition cursor-pointer ${
                              tk.is_completed
                                ? 'border-[#A5F3FC] bg-[#ECFEFF]/50'
                                : 'border-[#E5EBF2] hover:border-[#93C5FD]'
                            }`}
                          >
                            <input
                              type="checkbox"
                              checked={tk.is_completed}
                              onChange={() => handleToggleTask(m.id, tk.id, !tk.is_completed)}
                              className="sr-only"
                            />
                            {tk.is_completed ? (
                              <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-[#0891B2]" />
                            ) : (
                              <Circle className="mt-0.5 h-5 w-5 shrink-0 text-[#94A3B8]" />
                            )}
                            <span className={`text-sm ${tk.is_completed ? 'text-[#0E7490] line-through' : 'text-[#0B1628]'}`}>
                              {tk.task_name}
                            </span>
                          </label>
                        ))}
                      </div>
                    </div>

                    {/* Topics, Tools & Exercises */}
                    <div className="grid gap-4 sm:grid-cols-2">
                      <div className="rounded-xl bg-[#F8FAFC] p-4">
                        <h4 className="text-[11px] font-bold uppercase tracking-wider text-[#64748B]">
                          Topics to Study
                        </h4>
                        <ul className="mt-2 list-disc pl-4 space-y-1 text-xs text-[#334155]">
                          {m.topics.map((tp) => (
                            <li key={tp.id}>{tp.topic_name}</li>
                          ))}
                        </ul>
                      </div>
                      <div className="rounded-xl bg-[#F8FAFC] p-4 space-y-2">
                        <div>
                          <h4 className="text-[11px] font-bold uppercase tracking-wider text-[#64748B]">
                            Tools & Assignments
                          </h4>
                          <p className="mt-1 text-xs font-medium text-[#0B1628]">
                            Tools: {m.tools_to_learn.join(', ')}
                          </p>
                        </div>
                        <p className="text-xs text-[#475569]">
                          <strong>Exercise:</strong> {m.practical_exercises[0]}
                        </p>
                        <p className="text-xs text-[#475569]">
                          <strong>Outcome:</strong> {m.expected_outcomes[0]}
                        </p>
                      </div>
                    </div>

                    {/* Projects & Resources */}
                    {m.projects?.length > 0 && (
                      <div className="rounded-xl border border-[#BFDBFE] bg-[#EFF6FF]/60 p-4 flex flex-wrap items-center justify-between gap-2">
                        <div className="flex items-center gap-2 text-xs font-semibold text-[#1D4ED8]">
                          <FolderGit2 className="h-4 w-4" />
                          Month Project: {m.projects.map((p) => p.project_name).join(', ')}
                        </div>
                        <Link to={`/careers/${slug}/projects`} className="text-xs font-bold text-[#1D63ED] hover:underline">
                          Inspect Project →
                        </Link>
                      </div>
                    )}

                    {m.resources?.length > 0 && (
                      <div>
                        <h4 className="text-[11px] font-bold uppercase tracking-wider text-[#64748B] mb-2">
                          Trusted Learning Resources
                        </h4>
                        <div className="flex flex-wrap gap-2">
                          {m.resources.map((r) => (
                            <a
                              key={r.id}
                              href={r.resource_url}
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-center gap-1.5 rounded-lg border border-[#DCE3EC] bg-white px-3 py-1.5 text-xs font-semibold text-[#1D63ED] hover:border-[#1D63ED]"
                            >
                              {r.title} ({r.provider})
                              <ExternalLink className="h-3 w-3" />
                            </a>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
