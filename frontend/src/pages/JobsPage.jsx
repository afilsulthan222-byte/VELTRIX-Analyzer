import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Briefcase, PlusCircle, Search } from 'lucide-react';
import { api, extractErrorMessage } from '../services/api';

export function JobsPage() {
  const [jobs, setJobs] = useState([]);
  const [disclaimer, setDisclaimer] = useState('');
  const [q, setQ] = useState('');
  const [skill, setSkill] = useState('');
  const [location, setLocation] = useState('');
  const [jdTitle, setJdTitle] = useState('');
  const [jdText, setJdText] = useState('');
  const [jdError, setJdError] = useState('');
  const [savingJd, setSavingJd] = useState(false);
  const navigate = useNavigate();

  async function loadJobs(params = {}) {
    try {
      const { data } = await api.get('/jobs', { params });
      setJobs(data.items || []);
      setDisclaimer(data.disclaimer || '');
    } catch (err) {
      setJdError(extractErrorMessage(err));
    }
  }

  useEffect(() => {
    loadJobs();
  }, []);

  async function handleFilter(e) {
    e.preventDefault();
    loadJobs({ q, skill, location });
  }

  async function handleAnalyseJd(e) {
    e.preventDefault();
    setJdError('');
    setSavingJd(true);
    try {
      await api.post('/jobs/analyse', {
        title: jdTitle || 'Custom Target Role',
        description: jdText,
        save: true,
      });
      setJdTitle('');
      setJdText('');
      loadJobs({ q, skill, location });
    } catch (err) {
      setJdError(extractErrorMessage(err));
    } finally {
      setSavingJd(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <p className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">Job Discovery</p>
        <h1 className="mt-1 text-2xl font-extrabold text-[#0B1628]">Explore Roles & Analyse Job Descriptions</h1>
        {disclaimer && (
          <p className="mt-2 rounded-xl border border-[#BFDBFE] bg-[#EFF6FF] px-3.5 py-2 text-xs text-[#1E40AF]">
            {disclaimer}
          </p>
        )}
      </div>

      {/* Filters */}
      <form onSubmit={handleFilter} className="card-surface grid gap-3 rounded-2xl p-4 sm:grid-cols-4">
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Search role title…"
          className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
        />
        <input
          value={skill}
          onChange={(e) => setSkill(e.target.value)}
          placeholder="Filter by skill (e.g. Python)"
          className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
        />
        <input
          value={location}
          onChange={(e) => setLocation(e.target.value)}
          placeholder="Location (e.g. Remote)"
          className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
        />
        <button
          type="submit"
          className="inline-flex items-center justify-center gap-1.5 rounded-xl bg-[#0B1628] px-4 py-2 text-sm font-semibold text-white hover:bg-[#12233D] cursor-pointer"
        >
          <Search className="h-4 w-4" />
          Filter
        </button>
      </form>

      {/* Paste custom JD */}
      <form onSubmit={handleAnalyseJd} className="card-surface rounded-2xl p-6 space-y-3">
        <h2 className="flex items-center gap-2 text-base font-bold text-[#0B1628]">
          <PlusCircle className="h-4 w-4 text-[#1D63ED]" />
          Paste a Real Job Description
        </h2>
        <input
          value={jdTitle}
          onChange={(e) => setJdTitle(e.target.value)}
          placeholder="Role title (e.g. Backend Engineering Intern)"
          required
          className="w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
        />
        <textarea
          rows={4}
          value={jdText}
          onChange={(e) => setJdText(e.target.value)}
          required
          minLength={20}
          placeholder="Paste the job description with Required / Preferred skills…"
          className="w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
        />
        {jdError && <p className="text-xs text-[#991B1B]">{jdError}</p>}
        <button
          type="submit"
          disabled={savingJd}
          className="rounded-xl bg-[#1D63ED] px-5 py-2 text-sm font-semibold text-white hover:bg-[#1752C9] disabled:opacity-60 cursor-pointer"
        >
          {savingJd ? 'Analysing…' : 'Analyse & Save JD'}
        </button>
      </form>

      {/* Job cards */}
      <div className="grid gap-4 md:grid-cols-2">
        {jobs.map((job) => (
          <div key={job.id} className="card-surface flex flex-col rounded-2xl p-6">
            <div className="flex items-start justify-between gap-3">
              <div>
                <h3 className="text-base font-bold text-[#0B1628]">{job.title}</h3>
                <p className="text-xs text-[#64748B]">
                  {job.company} • {job.location} • {job.experience_level}
                </p>
              </div>
              {job.is_sample && (
                <span className="shrink-0 rounded-full border border-[#BFDBFE] bg-[#EFF6FF] px-2.5 py-0.5 text-[10px] font-semibold uppercase text-[#1D4ED8]">
                  Sample Data
                </span>
              )}
            </div>

            <div className="mt-4 space-y-2 text-xs">
              <div>
                <span className="font-bold text-[#0B1628]">Required: </span>
                <span className="text-[#475569]">{(job.required_skills || []).join(', ') || 'None detected'}</span>
              </div>
              <div>
                <span className="font-bold text-[#0B1628]">Preferred: </span>
                <span className="text-[#475569]">{(job.preferred_skills || []).join(', ') || 'None detected'}</span>
              </div>
            </div>

            <div className="mt-5 flex items-center gap-3 pt-3 border-t border-[#E5EBF2]">
              <button
                type="button"
                onClick={() => navigate(`/skill-gap?jobId=${job.id}`)}
                className="inline-flex items-center gap-1.5 rounded-xl bg-[#1D63ED] px-4 py-2 text-xs font-semibold text-white hover:bg-[#1752C9] cursor-pointer"
              >
                <Briefcase className="h-3.5 w-3.5" />
                Compare My Profile
              </button>
              {job.application_url && (
                <a
                  href={job.application_url}
                  target="_blank"
                  rel="noreferrer"
                  className="text-xs font-semibold text-[#1D63ED] hover:underline"
                >
                  Apply Link
                </a>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
