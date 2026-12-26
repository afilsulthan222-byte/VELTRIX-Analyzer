import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { CheckCircle2, HelpCircle, Play, ShieldAlert } from 'lucide-react';
import { api, extractErrorMessage } from '../services/api';

const STATUS_BADGE = {
  Found: 'bg-[#ECFEFF] text-[#0E7490] border-[#A5F3FC]',
  Unverified: 'bg-[#EFF6FF] text-[#1D4ED8] border-[#BFDBFE]',
  Missing: 'bg-[#F8FAFC] text-[#475569] border-[#CBD5E1]',
};

export function SkillGapPage() {
  const [searchParams] = useSearchParams();
  const [jobs, setJobs] = useState([]);
  const [resumes, setResumes] = useState([]);
  const [selectedJobId, setSelectedJobId] = useState(searchParams.get('jobId') || '');
  const [selectedResumeId, setSelectedResumeId] = useState('');
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Skill verification modal/drawer state
  const [activeCheck, setActiveCheck] = useState(null);
  const [answer, setAnswer] = useState('');
  const [evalResult, setEvalResult] = useState(null);
  const [verifying, setVerifying] = useState(false);

  useEffect(() => {
    api.get('/jobs').then(({ data }) => setJobs(data.items || [])).catch(() => {});
    api.get('/resumes').then(({ data }) => {
      setResumes(data || []);
      if (data?.length) setSelectedResumeId(String(data[0].id));
    }).catch(() => {});
  }, []);

  async function handleRun(e) {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const { data } = await api.post('/skills/gap-analysis', {
        resume_id: selectedResumeId ? Number(selectedResumeId) : undefined,
        job_id: selectedJobId ? Number(selectedJobId) : undefined,
        include_verification: true,
      });
      setAnalysis(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  async function startVerification(skillName) {
    setError('');
    setEvalResult(null);
    setAnswer('');
    try {
      const { data } = await api.post('/skills/verify/generate', { skill_name: skillName });
      setActiveCheck(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  async function submitVerification(e) {
    e.preventDefault();
    if (!activeCheck) return;
    setVerifying(true);
    try {
      const { data } = await api.post('/skills/verify', {
        assessment_id: activeCheck.assessment_id,
        user_answer: answer,
      });
      setEvalResult(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setVerifying(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <p className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">Skill Gap Analyser</p>
        <h1 className="mt-1 text-2xl font-extrabold text-[#0B1628]">Evidence-Based Gap Analysis</h1>
        <p className="mt-1 text-sm text-[#475569]">
          Runs our 6-node LangGraph workflow: Resume Intelligence → Job Analysis → Skill Gap → Verification → Planning → Review.
        </p>
      </div>

      <form onSubmit={handleRun} className="card-surface grid gap-4 rounded-2xl p-6 sm:grid-cols-3">
        <div>
          <label className="block text-xs font-semibold text-[#334155]">Select Resume</label>
          <select
            value={selectedResumeId}
            onChange={(e) => setSelectedResumeId(e.target.value)}
            required
            className="mt-1.5 w-full rounded-xl border border-[#DCE3EC] bg-white px-3 py-2 text-sm"
          >
            <option value="">Choose a resume…</option>
            {resumes.map((r) => (
              <option key={r.id} value={r.id}>
                {r.title} ({r.completion_pct}%)
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs font-semibold text-[#334155]">Select Role / JD</label>
          <select
            value={selectedJobId}
            onChange={(e) => setSelectedJobId(e.target.value)}
            required
            className="mt-1.5 w-full rounded-xl border border-[#DCE3EC] bg-white px-3 py-2 text-sm"
          >
            <option value="">Choose a role…</option>
            {jobs.map((j) => (
              <option key={j.id} value={j.id}>
                {j.title} {j.is_sample ? '(Sample)' : ''}
              </option>
            ))}
          </select>
        </div>
        <div className="flex items-end">
          <button
            type="submit"
            disabled={loading}
            className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-[#1D63ED] px-4 py-2.5 text-sm font-semibold text-white hover:bg-[#1752C9] disabled:opacity-60 cursor-pointer"
          >
            <Play className="h-4 w-4" />
            {loading ? 'Running workflow…' : 'Run Gap Analysis'}
          </button>
        </div>
      </form>

      {error && (
        <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-4 text-sm text-[#991B1B]">
          {error}
        </div>
      )}

      {analysis && (
        <div className="space-y-6">
          {/* Score banner */}
          <div className="rounded-2xl bg-[#0B1628] p-6 text-white">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-[#22D3EE]">
                  {analysis.orchestrator} • {analysis.ai_mode}
                </p>
                <h2 className="mt-1 text-xl font-bold">{analysis.job_title}</h2>
                <p className="mt-1 font-mono text-xs text-[#CBD5E1]">{analysis.score_summary.formula_note}</p>
              </div>
              <div className="text-right">
                <p className="text-[11px] uppercase tracking-wider text-[#94A3B8]">Coverage Score</p>
                <p className="text-4xl font-extrabold">
                  {analysis.score_summary.compatibility_score !== null
                    ? `${analysis.score_summary.compatibility_score}%`
                    : 'No score'}
                </p>
              </div>
            </div>
            <p className="mt-4 border-t border-white/10 pt-3 text-xs text-[#CBD5E1]">
              {analysis.score_summary.disclaimer}
            </p>
          </div>

          {/* Review notes */}
          {analysis.review_notes?.length > 0 && (
            <div className="rounded-2xl border border-[#A5F3FC] bg-[#ECFEFF] p-4 text-xs text-[#155E75]">
              <p className="font-bold">Recommendation Review Agent ({analysis.review_status}):</p>
              <ul className="mt-1 list-disc pl-4 space-y-0.5">
                {analysis.review_notes.map((n, i) => (
                  <li key={i}>{n}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Gaps list */}
          <div className="space-y-3">
            {analysis.gaps.map((g) => (
              <div key={`${g.skill_group}-${g.skill_name}`} className="card-surface rounded-2xl p-5">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="text-base font-bold text-[#0B1628]">{g.skill_name}</h3>
                      <span className="rounded-full bg-[#F1F5F9] px-2.5 py-0.5 text-[10px] font-semibold uppercase text-[#475569]">
                        {g.skill_group}
                      </span>
                      <span className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${STATUS_BADGE[g.status]}`}>
                        {g.status}
                      </span>
                    </div>
                    <p className="mt-2 text-sm text-[#475569]">{g.reason}</p>
                    {g.evidence_snippet && (
                      <p className="mt-1.5 rounded-lg bg-[#F8FAFC] px-3 py-1.5 text-xs text-[#334155]">
                        Evidence: “{g.evidence_snippet}”
                      </p>
                    )}
                    <p className="mt-2 text-xs font-medium text-[#1D63ED]">Next step: {g.next_step}</p>
                  </div>

                  {g.status !== 'Found' && (
                    <button
                      type="button"
                      onClick={() => startVerification(g.skill_name)}
                      className="inline-flex items-center gap-1.5 rounded-xl border border-[#1D63ED] px-3 py-1.5 text-xs font-semibold text-[#1D63ED] hover:bg-[#EFF6FF] cursor-pointer"
                    >
                      <HelpCircle className="h-3.5 w-3.5" />
                      Verify Skill
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Interactive Skill Verification card */}
      {activeCheck && (
        <div className="card-surface rounded-2xl border-2 border-[#1D63ED] p-6 space-y-4">
          <div className="flex items-start justify-between gap-3">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">
                Skill Verification Check • {activeCheck.skill_name}
              </span>
              <h3 className="mt-1 text-base font-bold text-[#0B1628]">{activeCheck.question}</h3>
              <p className="mt-1.5 text-xs text-[#475569]">{activeCheck.practical_task}</p>
            </div>
            <button
              type="button"
              onClick={() => setActiveCheck(null)}
              className="text-xs font-semibold text-[#64748B] hover:text-[#0B1628] cursor-pointer"
            >
              Close
            </button>
          </div>

          <ul className="rounded-xl bg-[#F8FAFC] p-3 text-xs text-[#475569] list-disc pl-6 space-y-1">
            {activeCheck.criteria.map((c, i) => (
              <li key={i}>{c}</li>
            ))}
          </ul>

          <form onSubmit={submitVerification} className="space-y-3">
            <textarea
              rows={4}
              required
              minLength={5}
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
              placeholder="Write your explanation or approach in your own words…"
              className="w-full rounded-xl border border-[#DCE3EC] px-3.5 py-2.5 text-sm"
            />
            <button
              type="submit"
              disabled={verifying}
              className="rounded-xl bg-[#1D63ED] px-5 py-2 text-sm font-semibold text-white hover:bg-[#1752C9] disabled:opacity-60 cursor-pointer"
            >
              {verifying ? 'Evaluating…' : 'Evaluate Answer'}
            </button>
          </form>

          {evalResult && (
            <div className="rounded-xl border border-[#A5F3FC] bg-[#ECFEFF] p-4 space-y-1.5">
              <div className="flex items-center gap-2 text-sm font-bold text-[#0E7490]">
                <CheckCircle2 className="h-4 w-4" />
                {evalResult.indicative_level} — {evalResult.score}/100
              </div>
              <p className="text-xs text-[#155E75]">{evalResult.feedback}</p>
              <p className="flex items-start gap-1.5 text-[11px] text-[#475569]">
                <ShieldAlert className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                {evalResult.uncertainty_note}
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
