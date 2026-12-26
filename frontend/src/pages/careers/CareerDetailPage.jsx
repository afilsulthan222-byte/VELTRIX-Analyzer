import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  ArrowRight,
  BookmarkCheck,
  BookmarkPlus,
  CheckCircle2,
  FolderGit2,
  GraduationCap,
  Layers,
  Target,
} from 'lucide-react';
import { api, extractErrorMessage } from '../../services/api';
import { useAuth } from '../../context/AuthContext';

export function CareerDetailPage() {
  const { slug } = useParams();
  const { user } = useAuth();
  const [career, setCareer] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [savedNotice, setSavedNotice] = useState('');

  useEffect(() => {
    setLoading(true);
    api
      .get(`/careers/${slug}`)
      .then(({ data }) => setCareer(data))
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  }, [slug]);

  async function handleSelectCareer(isPrimary) {
    setSavedNotice('');
    setError('');
    try {
      await api.post('/users/me/careers', { career_id: career.id, is_primary: isPrimary });
      setSavedNotice(
        isPrimary
          ? `Set ${career.title} as your primary career! Your progress stays independent per career.`
          : `Saved ${career.title} to your interested careers.`
      );
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  if (loading) return <div className="py-16 text-center text-sm text-[#64748B]">Loading career overview…</div>;
  if (error && !career) {
    return (
      <div className="mx-auto max-w-4xl p-6">
        <div className="rounded-2xl border border-[#FECACA] bg-[#FEF2F2] p-6 text-sm text-[#991B1B]">{error}</div>
      </div>
    );
  }
  if (!career) return null;

  return (
    <section className="bg-[#F4F6F9] py-10 min-h-[calc(100vh-140px)]">
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8 space-y-6">
        <Link to="/careers" className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#1D63ED] hover:underline">
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Explore Careers
        </Link>

        {/* Hero Banner */}
        <div className="rounded-3xl bg-[#0B1628] p-7 sm:p-10 text-white">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div className="max-w-2xl">
              <span className="text-xs font-bold uppercase tracking-wider text-[#22D3EE]">
                CAREER • {career.category} • {career.difficulty}
              </span>
              <h1 className="mt-2 text-3xl font-extrabold sm:text-4xl">{career.title}</h1>
              <p className="mt-3 text-sm leading-relaxed text-[#CBD5E1]">{career.overview}</p>
            </div>
            <div className="rounded-2xl border border-white/15 bg-[#12233D] p-4 min-w-[200px]">
              <p className="text-[11px] font-semibold uppercase tracking-wider text-[#93C5FD]">
                Your Progress
              </p>
              <p className="mt-1 text-3xl font-extrabold">{career.progress_pct}%</p>
              <p className="text-xs text-[#CBD5E1]">
                {career.completed_tasks} / {career.total_tasks} tasks • 12 Months
              </p>
            </div>
          </div>

          <div className="mt-6 flex flex-wrap gap-3">
            <Link
              to={`/careers/${career.slug}/roadmap`}
              className="inline-flex items-center gap-2 rounded-xl bg-[#1D63ED] px-5 py-2.5 text-sm font-semibold text-white hover:bg-[#1752C9]"
            >
              <Layers className="h-4 w-4" />
              Open 12-Month Roadmap
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              to={`/careers/${career.slug}/projects`}
              className="inline-flex items-center gap-2 rounded-xl border border-white/20 bg-white/10 px-4 py-2.5 text-sm font-semibold text-white hover:bg-white/15"
            >
              <FolderGit2 className="h-4 w-4" />
              View Projects ({career.projects?.length || 0})
            </Link>
            {user ? (
              <>
                <button
                  type="button"
                  onClick={() => handleSelectCareer(true)}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-[#0891B2] px-4 py-2.5 text-xs font-semibold text-white hover:bg-[#0E7490] cursor-pointer"
                >
                  <BookmarkCheck className="h-4 w-4" />
                  Set Primary Career
                </button>
                <button
                  type="button"
                  onClick={() => handleSelectCareer(false)}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-white/20 px-4 py-2.5 text-xs font-semibold text-white hover:bg-white/10 cursor-pointer"
                >
                  <BookmarkPlus className="h-4 w-4" />
                  Save Career
                </button>
              </>
            ) : (
              <Link
                to="/login"
                className="inline-flex items-center gap-1.5 rounded-xl border border-white/20 px-4 py-2.5 text-xs font-semibold text-[#BAE6FD] hover:bg-white/10"
              >
                Sign in to save progress
              </Link>
            )}
          </div>
        </div>

        {savedNotice && (
          <div className="rounded-xl border border-[#A5F3FC] bg-[#ECFEFF] p-3.5 text-sm font-medium text-[#0E7490]">
            {savedNotice}
          </div>
        )}
        {error && (
          <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3.5 text-sm text-[#991B1B]">
            {error}
          </div>
        )}

        {/* Overview & Responsibilities */}
        <div className="grid gap-6 lg:grid-cols-12">
          <div className="card-surface rounded-2xl p-6 lg:col-span-6 space-y-3">
            <h2 className="text-base font-bold text-[#0B1628]">What Does a {career.title} Do?</h2>
            <p className="text-sm leading-relaxed text-[#475569]">{career.what_they_do}</p>
            <h3 className="pt-2 text-xs font-bold uppercase tracking-wider text-[#64748B]">
              Daily Responsibilities
            </h3>
            <ul className="space-y-2 text-sm text-[#334155]">
              {(career.daily_responsibilities || []).map((item) => (
                <li key={item} className="flex items-start gap-2">
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#0891B2]" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="card-surface rounded-2xl p-6 lg:col-span-6 space-y-5">
            <div>
              <h2 className="text-base font-bold text-[#0B1628]">Required Technical Skills</h2>
              <div className="mt-3 flex flex-wrap gap-2">
                {(career.required_skills || []).map((s) => (
                  <span key={s} className="rounded-lg border border-[#BFDBFE] bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D4ED8]">
                    {s}
                  </span>
                ))}
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-[#64748B]">Programming Languages</h3>
                <p className="mt-1.5 text-sm font-medium text-[#0B1628]">
                  {(career.programming_languages || []).join(', ')}
                </p>
              </div>
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-[#64748B]">Tools & Technologies</h3>
                <p className="mt-1.5 text-sm text-[#475569]">
                  {(career.tools_technologies || []).join(', ')}
                </p>
              </div>
            </div>

            <div className="rounded-xl bg-[#F8FAFC] p-4 space-y-2">
              <p className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-[#64748B]">
                <GraduationCap className="h-4 w-4 text-[#1D63ED]" />
                Educational Requirements
              </p>
              <p className="text-xs leading-relaxed text-[#334155]">{career.education_requirements}</p>
            </div>
          </div>
        </div>

        {/* Career Opportunities & Readiness CTA */}
        <div className="grid gap-6 lg:grid-cols-12">
          <div className="card-surface rounded-2xl p-6 lg:col-span-7">
            <h2 className="text-base font-bold text-[#0B1628]">Career Opportunities & Job Titles</h2>
            <div className="mt-3 flex flex-wrap gap-2">
              {(career.career_opportunities || []).map((role) => (
                <span key={role} className="rounded-xl border border-[#DCE3EC] bg-[#F8FAFC] px-3.5 py-2 text-xs font-semibold text-[#0B1628]">
                  {role}
                </span>
              ))}
            </div>
          </div>

          <div className="card-surface rounded-2xl p-6 lg:col-span-5 flex flex-col justify-between">
            <div>
              <h2 className="flex items-center gap-2 text-base font-bold text-[#0B1628]">
                <Target className="h-5 w-5 text-[#1D63ED]" />
                Career Readiness Assessment
              </h2>
              <p className="mt-1.5 text-xs leading-relaxed text-[#475569]">
                Compare your resume against {career.title} requirements or track your monthly progress on your Career Dashboard.
              </p>
            </div>
            <div className="mt-4 flex flex-wrap gap-2">
              <Link
                to="/skill-gap"
                className="rounded-xl bg-[#1D63ED] px-4 py-2 text-xs font-semibold text-white hover:bg-[#1752C9]"
              >
                Run Skill Gap Check
              </Link>
              <Link
                to="/career-dashboard"
                className="rounded-xl border border-[#DCE3EC] px-4 py-2 text-xs font-semibold text-[#0B1628] hover:border-[#1D63ED]"
              >
                Career Dashboard
              </Link>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
