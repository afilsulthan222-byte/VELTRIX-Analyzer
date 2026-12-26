import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, Circle, FolderGit2 } from 'lucide-react';
import { api, extractErrorMessage } from '../../services/api';
import { useAuth } from '../../context/AuthContext';

export function CareerProjectsPage() {
  const { slug } = useParams();
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [error, setError] = useState('');

  async function load() {
    setError('');
    try {
      const res = await api.get(`/careers/${slug}/projects`);
      setData(res.data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  useEffect(() => {
    load();
  }, [slug]);

  async function toggleProject(projectId, isCompleted) {
    if (!user) {
      setError('Please sign in to mark projects as completed.');
      return;
    }
    try {
      await api.put(`/users/me/career-progress/projects/${projectId}`, {
        career_id: data.career.id,
        is_completed: isCompleted,
      });
      await load();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  if (!data) return <div className="py-16 text-center text-sm text-[#64748B]">{error || 'Loading projects…'}</div>;

  return (
    <section className="bg-[#F4F6F9] py-10 min-h-[calc(100vh-140px)]">
      <div className="mx-auto max-w-5xl px-4 sm:px-6 lg:px-8 space-y-6">
        <Link to={`/careers/${slug}`} className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#1D63ED] hover:underline">
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to {data.career.title} Overview
        </Link>

        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-[#0891B2]">
            Project-Based Learning
          </span>
          <h1 className="mt-1 text-3xl font-extrabold text-[#0B1628]">
            {data.career.title} Practical Projects
          </h1>
          <p className="mt-1 text-sm text-[#475569]">
            Build real portfolio projects to turn Unverified skills into evidence-backed Found skills.
          </p>
        </div>

        {error && <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3 text-xs text-[#991B1B]">{error}</div>}

        <div className="grid gap-5 md:grid-cols-2">
          {data.projects.map((p) => (
            <div key={p.id} className="card-surface flex flex-col rounded-2xl p-6 space-y-4">
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2.5">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#EFF6FF] text-[#1D63ED]">
                    <FolderGit2 className="h-5 w-5" />
                  </div>
                  <div>
                    <h2 className="text-base font-bold text-[#0B1628]">{p.project_name}</h2>
                    <p className="text-[11px] font-semibold text-[#64748B]">
                      {p.difficulty} {p.is_major ? '• Major Capstone' : '• Practical Project'}
                    </p>
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => toggleProject(p.id, !p.is_completed)}
                  className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-xs font-semibold cursor-pointer ${
                    p.is_completed
                      ? 'border-[#A5F3FC] bg-[#ECFEFF] text-[#0E7490]'
                      : 'border-[#DCE3EC] bg-white text-[#475569]'
                  }`}
                >
                  {p.is_completed ? <CheckCircle2 className="h-3.5 w-3.5" /> : <Circle className="h-3.5 w-3.5" />}
                  {p.is_completed ? 'Completed' : 'Mark Done'}
                </button>
              </div>

              <p className="text-sm text-[#475569]">{p.description}</p>

              <div className="flex flex-wrap gap-1.5">
                {p.technologies.map((t) => (
                  <span key={t} className="rounded-md bg-[#F1F5F9] px-2 py-0.5 text-[11px] font-medium text-[#334155]">
                    {t}
                  </span>
                ))}
              </div>

              <div className="rounded-xl bg-[#F8FAFC] p-3.5 text-xs text-[#334155] space-y-1.5">
                <p className="font-bold text-[#0B1628]">Implementation Tasks:</p>
                <ul className="list-disc pl-4 space-y-0.5">
                  {p.implementation_tasks.map((tk) => <li key={tk}>{tk}</li>)}
                </ul>
                <p className="pt-1 text-[#0E7490]"><strong>Expected Output:</strong> {p.expected_output}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
