import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, ArrowRight, CheckCircle2, Circle, ExternalLink } from 'lucide-react';
import { api, extractErrorMessage } from '../../services/api';
import { useAuth } from '../../context/AuthContext';

export function CareerMonthPage() {
  const { slug, monthNumber } = useParams();
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [error, setError] = useState('');

  async function load() {
    setError('');
    try {
      const res = await api.get(`/careers/${slug}/months/${monthNumber}`);
      setData(res.data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  useEffect(() => {
    load();
  }, [slug, monthNumber]);

  async function toggleTask(taskId, isCompleted) {
    if (!user) {
      setError('Please sign in to save task progress.');
      return;
    }
    try {
      await api.put(`/users/me/career-progress/tasks/${taskId}`, {
        career_id: data.career.id,
        month_id: data.month.id,
        is_completed: isCompleted,
      });
      await load();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  if (!data) return <div className="py-16 text-center text-sm text-[#64748B]">{error || 'Loading month details…'}</div>;

  const { career, month } = data;
  const num = month.month_number;

  return (
    <section className="bg-[#F4F6F9] py-10 min-h-[calc(100vh-140px)]">
      <div className="mx-auto max-w-4xl px-4 sm:px-6 lg:px-8 space-y-6">
        <Link to={`/careers/${slug}/roadmap`} className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#1D63ED] hover:underline">
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to {career.title} 12-Month Roadmap
        </Link>

        <div className="card-surface rounded-2xl p-6 sm:p-8 space-y-6">
          <div className="flex flex-wrap items-start justify-between gap-4 border-b border-[#E5EBF2] pb-4">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-[#0891B2]">
                {career.title} • Month {num} of 12
              </span>
              <h1 className="mt-1 text-2xl font-extrabold text-[#0B1628]">{month.title}</h1>
              <p className="mt-2 text-sm text-[#475569]">{month.description}</p>
            </div>
            <div className="text-right">
              <p className="text-2xl font-extrabold text-[#0B1628]">{month.progress_pct}%</p>
              <p className="text-xs text-[#64748B]">{month.completed_tasks}/{month.total_tasks} tasks</p>
            </div>
          </div>

          {error && <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3 text-xs text-[#991B1B]">{error}</div>}

          <div>
            <h2 className="text-xs font-bold uppercase tracking-wider text-[#64748B] mb-2">Tasks</h2>
            <div className="space-y-2">
              {month.tasks.map((tk) => (
                <label
                  key={tk.id}
                  className="flex items-start gap-3 rounded-xl border border-[#E5EBF2] p-3 cursor-pointer hover:border-[#93C5FD]"
                >
                  <input
                    type="checkbox"
                    checked={tk.is_completed}
                    onChange={() => toggleTask(tk.id, !tk.is_completed)}
                    className="sr-only"
                  />
                  {tk.is_completed ? (
                    <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-[#0891B2]" />
                  ) : (
                    <Circle className="mt-0.5 h-5 w-5 shrink-0 text-[#94A3B8]" />
                  )}
                  <span className={`text-sm ${tk.is_completed ? 'line-through text-[#0E7490]' : 'text-[#0B1628]'}`}>
                    {tk.task_name}
                  </span>
                </label>
              ))}
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="rounded-xl bg-[#F8FAFC] p-4">
              <h3 className="text-xs font-bold uppercase tracking-wider text-[#64748B]">Learning Objectives</h3>
              <ul className="mt-2 list-disc pl-4 space-y-1 text-xs text-[#334155]">
                {month.learning_objectives.map((o) => <li key={o}>{o}</li>)}
              </ul>
            </div>
            <div className="rounded-xl bg-[#F8FAFC] p-4">
              <h3 className="text-xs font-bold uppercase tracking-wider text-[#64748B]">Topics & Tools</h3>
              <p className="mt-2 text-xs text-[#334155]"><strong>Topics:</strong> {month.topics.map((t) => t.topic_name).join(', ')}</p>
              <p className="mt-1.5 text-xs text-[#334155]"><strong>Tools:</strong> {month.tools_to_learn.join(', ')}</p>
              <p className="mt-1.5 text-xs text-[#334155]"><strong>Assignment:</strong> {month.assignments[0]}</p>
            </div>
          </div>

          {month.resources?.length > 0 && (
            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-[#64748B] mb-2">Resources</h3>
              <div className="flex flex-wrap gap-2">
                {month.resources.map((r) => (
                  <a
                    key={r.id}
                    href={r.resource_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1.5 rounded-lg border border-[#DCE3EC] px-3 py-1.5 text-xs font-semibold text-[#1D63ED] hover:border-[#1D63ED]"
                  >
                    {r.title} <ExternalLink className="h-3 w-3" />
                  </a>
                ))}
              </div>
            </div>
          )}

          <div className="flex items-center justify-between border-t border-[#E5EBF2] pt-4">
            {num > 1 ? (
              <Link to={`/careers/${slug}/months/${num - 1}`} className="inline-flex items-center gap-1.5 rounded-xl border border-[#DCE3EC] px-4 py-2 text-xs font-semibold text-[#0B1628]">
                <ArrowLeft className="h-3.5 w-3.5" /> Month {num - 1}
              </Link>
            ) : <span />}
            {num < 12 && (
              <Link to={`/careers/${slug}/months/${num + 1}`} className="inline-flex items-center gap-1.5 rounded-xl bg-[#1D63ED] px-4 py-2 text-xs font-semibold text-white">
                Month {num + 1} <ArrowRight className="h-3.5 w-3.5" />
              </Link>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
