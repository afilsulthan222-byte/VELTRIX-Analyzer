import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Bar,
  BarChart,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  Award,
  BookOpen,
  Calculator,
  GitCompareArrows,
  History,
  Plus,
  Settings,
  Trash2,
} from 'lucide-react';
import { api, extractErrorMessage } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { ScoringSimulator } from '../components/ScoringSimulator';

const TABS = [
  { id: 'scorer', label: 'Universal Scorer', icon: Calculator },
  { id: 'academic', label: 'Academic Subjects', icon: BookOpen },
  { id: 'compare', label: 'Compare Careers', icon: GitCompareArrows },
  { id: 'history', label: 'Score History', icon: History },
  { id: 'admin', label: 'Admin Controls', icon: Settings },
];

const STATUS_ORDER = ['Found', 'Unverified', 'Missing'];
const STATUS_STYLES = {
  Found: 'bg-[#ECFEFF] text-[#0E7490] border-[#A5F3FC]',
  Unverified: 'bg-[#EFF6FF] text-[#1D4ED8] border-[#BFDBFE]',
  Missing: 'bg-[#F8FAFC] text-[#475569] border-[#CBD5E1]',
};

export function ScoringPage() {
  const { user } = useAuth();
  const [tab, setTab] = useState('scorer');
  const [mode, setMode] = useState(user ? 'real' : 'demo');

  // Catalogs
  const [careers, setCareers] = useState([]);
  const [eduOptions, setEduOptions] = useState({ domains: [], degrees: [], departments: [] });
  const [selectedCareerSlug, setSelectedCareerSlug] = useState('data-scientist');
  const [selectedDeptId, setSelectedDeptId] = useState('');
  const [activeProfile, setActiveProfile] = useState(null);

  // Real Scoring state
  const [overrides, setOverrides] = useState({});
  const [result, setResult] = useState(null);
  const [calculating, setCalculating] = useState(false);
  const [error, setError] = useState('');

  // Academic Subjects state
  const [deptSubjects, setDeptSubjects] = useState([]);
  const [academicData, setAcademicData] = useState(null);
  const [subjForm, setSubjForm] = useState({
    subject_name: '',
    internal_marks: '22',
    external_marks: '60',
    max_marks: '100',
    grade: 'A',
    academic_year: '2026',
    semester: 'Sem 6',
    is_custom: false,
  });

  // Comparison & History state
  const [compareSlugs, setCompareSlugs] = useState(['data-scientist', 'ai-engineer', 'frontend-developer']);
  const [comparison, setComparison] = useState([]);
  const [history, setHistory] = useState([]);

  // Admin state
  const [adminMsg, setAdminMsg] = useState('');
  const [adminDomain, setAdminDomain] = useState({ name: '', description: '', skills: '' });
  const [adminSubject, setAdminSubject] = useState({ domain_name: 'Computer Science & IT', name: '', default_max_marks: '100' });
  const [adminProfile, setAdminProfile] = useState({
    slug: '',
    career_title: '',
    domain_name: 'Computer Science & IT',
    required_skills: '',
    preferred_skills: '',
    required_weight: '0.8',
    preferred_weight: '0.2',
  });

  useEffect(() => {
    api.get('/scoring/careers').then(({ data }) => setCareers(data.items || [])).catch(() => {});
    api.get('/scoring/education-options').then(({ data }) => {
      setEduOptions(data);
      if (data.departments?.length) setSelectedDeptId(String(data.departments[0].id));
    }).catch(() => {});
  }, []);

  useEffect(() => {
    if (!selectedCareerSlug) return;
    api
      .get(`/scoring/profiles/${selectedCareerSlug}`)
      .then(({ data }) => {
        setActiveProfile(data);
        setOverrides({});
      })
      .catch(() => {});
  }, [selectedCareerSlug]);

  useEffect(() => {
    if (!selectedDeptId) return;
    api
      .get('/scoring/subjects', { params: { department_id: selectedDeptId } })
      .then(({ data }) => {
        setDeptSubjects(data.items || []);
        if (data.items?.length) {
          setSubjForm((prev) => ({ ...prev, subject_name: data.items[0].name, is_custom: false }));
        }
      })
      .catch(() => {});
  }, [selectedDeptId]);

  async function loadAcademic() {
    if (!user) return;
    try {
      const { data } = await api.get('/scoring/academic');
      setAcademicData(data);
    } catch {}
  }

  async function loadHistory() {
    if (!user) return;
    try {
      const { data } = await api.get('/scoring/results');
      setHistory(data.items || []);
    } catch {}
  }

  async function loadComparison() {
    if (!user) return;
    try {
      const { data } = await api.get('/scoring/career-comparison', {
        params: { slugs: compareSlugs.join(',') },
      });
      setComparison(data.items || []);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  useEffect(() => {
    if (user && tab === 'academic') loadAcademic();
    if (user && tab === 'history') loadHistory();
    if (user && tab === 'compare') loadComparison();
  }, [user, tab]);

  async function handleCalculateReal() {
    if (!user) {
      setError('Please sign in to calculate and save your Real User Score.');
      return;
    }
    setError('');
    setCalculating(true);
    try {
      const deptObj = eduOptions.departments.find((d) => String(d.id) === selectedDeptId);
      const manual_overrides = Object.entries(overrides).map(([skill_name, val]) => ({
        skill_name,
        group: val.group || 'required',
        status: val.status,
        evidence: val.evidence || '',
        included: val.included !== false,
      }));
      const { data } = await api.post('/scoring/calculate', {
        career_slug: selectedCareerSlug,
        department_name: deptObj?.name || '',
        mode: 'real',
        manual_overrides,
      });
      setResult(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setCalculating(false);
    }
  }

  function cycleSkillOverride(skillName, group, currentStatus) {
    const next = STATUS_ORDER[(STATUS_ORDER.indexOf(currentStatus) + 1) % STATUS_ORDER.length];
    setOverrides((prev) => ({
      ...prev,
      [skillName]: { ...prev[skillName], group, status: next },
    }));
  }

  async function handleSaveSubjectMark(e) {
    e.preventDefault();
    setError('');
    try {
      const deptObj = eduOptions.departments.find((d) => String(d.id) === selectedDeptId);
      await api.post('/scoring/academic', {
        subject_name: subjForm.subject_name,
        department_name: deptObj?.name || '',
        internal_marks: Number(subjForm.internal_marks),
        external_marks: Number(subjForm.external_marks),
        max_marks: Number(subjForm.max_marks),
        grade: subjForm.grade,
        academic_year: subjForm.academic_year,
        semester: subjForm.semester,
        is_custom: subjForm.is_custom,
      });
      await loadAcademic();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  async function handleAdminSubmit(kind, e) {
    e.preventDefault();
    setAdminMsg('');
    setError('');
    try {
      if (kind === 'domain') {
        await api.post('/scoring/admin/domains', {
          name: adminDomain.name,
          description: adminDomain.description,
          skills: adminDomain.skills.split(',').map((s) => s.trim()).filter(Boolean),
        });
        setAdminMsg(`Added domain "${adminDomain.name}".`);
        setAdminDomain({ name: '', description: '', skills: '' });
      } else if (kind === 'subject') {
        await api.post('/scoring/admin/subjects', {
          department_id: selectedDeptId ? Number(selectedDeptId) : null,
          domain_name: adminSubject.domain_name,
          name: adminSubject.name,
          default_max_marks: Number(adminSubject.default_max_marks),
        });
        setAdminMsg(`Added subject "${adminSubject.name}".`);
        setAdminSubject({ ...adminSubject, name: '' });
      } else {
        const { data } = await api.post('/scoring/admin/profiles', {
          slug: adminProfile.slug,
          career_title: adminProfile.career_title,
          domain_name: adminProfile.domain_name,
          required_skills: adminProfile.required_skills.split(',').map((s) => s.trim()).filter(Boolean),
          preferred_skills: adminProfile.preferred_skills.split(',').map((s) => s.trim()).filter(Boolean),
          required_weight: Number(adminProfile.required_weight),
          preferred_weight: Number(adminProfile.preferred_weight),
        });
        setCareers((prev) => [...prev.filter((c) => c.slug !== data.slug), data]);
        setAdminMsg(`Saved career scoring profile "${data.career_title}".`);
      }
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  const radarData = result?.readiness_breakdown?.dimensions
    ? Object.entries(result.readiness_breakdown.dimensions)
        .filter(([, v]) => v !== null)
        .map(([k, v]) => ({
          dimension: k.replace('_', ' ').replace(/\b\w/g, (c) => c.toUpperCase()),
          score: v,
        }))
    : [];

  return (
    <section className="bg-[#F4F6F9] py-10 min-h-[calc(100vh-140px)]">
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8 space-y-6">
        {/* Header + Demo vs Real Mode Switcher */}
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">
              Universal Intelligent Scoring Engine
            </span>
            <h1 className="mt-1 text-3xl font-extrabold text-[#0B1628]">
              Evidence-Based Career & Academic Scoring
            </h1>
            <p className="mt-1 text-sm text-[#475569]">
              Supports CS, Mechanical, Civil, Electrical, Data/AI, Commerce, and custom subjects — separating Skill Match, Career Readiness, and Academic Marks.
            </p>
          </div>

          <div className="inline-flex rounded-xl border border-[#DCE3EC] bg-white p-1">
            <button
              type="button"
              onClick={() => setMode('real')}
              className={`rounded-lg px-3.5 py-1.5 text-xs font-semibold cursor-pointer ${
                mode === 'real' ? 'bg-[#1D63ED] text-white' : 'text-[#475569]'
              }`}
            >
              Real User Mode
            </button>
            <button
              type="button"
              onClick={() => setMode('demo')}
              className={`rounded-lg px-3.5 py-1.5 text-xs font-semibold cursor-pointer ${
                mode === 'demo' ? 'bg-[#0B1628] text-white' : 'text-[#475569]'
              }`}
            >
              Demo Mode (Sample Data)
            </button>
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="flex flex-wrap gap-2">
          {TABS.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              type="button"
              onClick={() => setTab(id)}
              className={`inline-flex items-center gap-1.5 rounded-xl border px-3.5 py-2 text-xs font-semibold transition cursor-pointer ${
                tab === id
                  ? 'border-[#1D63ED] bg-[#1D63ED] text-white'
                  : 'border-[#DCE3EC] bg-white text-[#475569] hover:border-[#1D63ED]'
              }`}
            >
              <Icon className="h-3.5 w-3.5" />
              {label}
            </button>
          ))}
        </div>

        {error && (
          <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3.5 text-sm text-[#991B1B]">
            {error}
          </div>
        )}

        {/* TAB 1: UNIVERSAL SCORER */}
        {tab === 'scorer' && (
          mode === 'demo' ? (
            <div className="space-y-4">
              <div className="rounded-xl border border-[#BFDBFE] bg-[#EFF6FF] p-3 text-xs text-[#1E40AF]">
                <strong>Demo Mode:</strong> Uses illustrative sample data only — never mixed with your real profile or database scores.
              </div>
              <ScoringSimulator />
            </div>
          ) : (
            <div className="space-y-6">
              {!user && (
                <div className="rounded-xl border border-[#FDE68A] bg-[#FFFBEB] p-4 text-sm text-[#92400E] flex flex-wrap items-center justify-between gap-2">
                  <span>Sign in to compute and save real scores from your resume, projects, and academic subjects.</span>
                  <Link to="/login" className="rounded-lg bg-[#1D63ED] px-3.5 py-1.5 text-xs font-semibold text-white">
                    Sign In
                  </Link>
                </div>
              )}

              {/* Selection Bar */}
              <div className="card-surface rounded-2xl p-6 grid gap-4 md:grid-cols-3">
                <div>
                  <label className="block text-xs font-semibold text-[#334155]">Select Target Career</label>
                  <select
                    value={selectedCareerSlug}
                    onChange={(e) => setSelectedCareerSlug(e.target.value)}
                    className="mt-1.5 w-full rounded-xl border border-[#DCE3EC] bg-white px-3 py-2 text-sm font-semibold"
                  >
                    {careers.map((c) => (
                      <option key={c.slug} value={c.slug}>
                        {c.career_title} ({c.domain_name})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-[#334155]">Academic Department / Stream</label>
                  <select
                    value={selectedDeptId}
                    onChange={(e) => setSelectedDeptId(e.target.value)}
                    className="mt-1.5 w-full rounded-xl border border-[#DCE3EC] bg-white px-3 py-2 text-sm"
                  >
                    {eduOptions.departments.map((dp) => (
                      <option key={dp.id} value={dp.id}>
                        {dp.name}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="flex items-end">
                  <button
                    type="button"
                    disabled={calculating}
                    onClick={handleCalculateReal}
                    className="w-full rounded-xl bg-[#1D63ED] px-4 py-2.5 text-sm font-semibold text-white hover:bg-[#1752C9] disabled:opacity-60 cursor-pointer"
                  >
                    {calculating ? 'Calculating Real Score…' : 'Calculate & Save Real Score'}
                  </button>
                </div>
              </div>

              {/* Career Skill Criteria Preview + Manual Evidence Overrides */}
              {activeProfile && (
                <div className="card-surface rounded-2xl p-6 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h2 className="text-base font-bold text-[#0B1628]">
                      {activeProfile.career_title} Criteria ({Math.round(activeProfile.required_weight * 100)}% Required / {Math.round(activeProfile.preferred_weight * 100)}% Preferred)
                    </h2>
                    <span className="text-xs text-[#64748B]">
                      Optional: click a skill badge below to submit a manual status override before calculating.
                    </span>
                  </div>

                  <div className="grid gap-4 md:grid-cols-2">
                    {[
                      ['Required Skills', activeProfile.required_skills, 'required'],
                      ['Preferred Skills', activeProfile.preferred_skills, 'preferred'],
                    ].map(([heading, list, group]) => (
                      <div key={group} className="space-y-2">
                        <p className="text-xs font-bold uppercase tracking-wider text-[#64748B]">{heading}</p>
                        {list.map((sk) => {
                          const liveItem = result?.skill_breakdown?.find((b) => b.skill_name === sk);
                          const ov = overrides[sk];
                          const status = ov?.status || liveItem?.status || 'Missing';
                          return (
                            <div key={sk} className="flex items-center justify-between rounded-xl border border-[#E5EBF2] px-3 py-2">
                              <span className="text-sm font-medium text-[#0B1628]">{sk}</span>
                              <button
                                type="button"
                                onClick={() => cycleSkillOverride(sk, group, status)}
                                className={`rounded-lg border px-2.5 py-0.5 text-xs font-semibold cursor-pointer ${STATUS_STYLES[status]}`}
                              >
                                {status}
                              </button>
                            </div>
                          );
                        })}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Results & Charts */}
              {result && (
                <div className="space-y-6">
                  <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
                    <div className="rounded-2xl bg-[#0B1628] p-5 text-white">
                      <p className="text-[11px] font-semibold uppercase text-[#22D3EE]">Skill Match (80/20)</p>
                      <p className="mt-2 text-3xl font-extrabold">
                        {result.skill_match_score !== null ? `${result.skill_match_score}%` : 'No score'}
                      </p>
                    </div>
                    <div className="card-surface rounded-2xl p-5">
                      <p className="text-[11px] font-semibold uppercase text-[#1D63ED]">Career Readiness</p>
                      <p className="mt-2 text-3xl font-extrabold text-[#0B1628]">
                        {result.career_readiness_score !== null ? `${result.career_readiness_score}%` : '—'}
                      </p>
                    </div>
                    <div className="card-surface rounded-2xl p-5">
                      <p className="text-[11px] font-semibold uppercase text-[#64748B]">Academic Score</p>
                      <p className="mt-2 text-3xl font-extrabold text-[#0B1628]">
                        {result.academic_score !== null ? `${result.academic_score}%` : 'Not entered'}
                      </p>
                    </div>
                    <div className="card-surface rounded-2xl p-5">
                      <p className="text-[11px] font-semibold uppercase text-[#64748B]">Projects Score</p>
                      <p className="mt-2 text-3xl font-extrabold text-[#0B1628]">
                        {result.project_score !== null ? `${result.project_score}%` : '—'}
                      </p>
                    </div>
                    <div className="card-surface rounded-2xl p-5">
                      <p className="text-[11px] font-semibold uppercase text-[#64748B]">Experience Score</p>
                      <p className="mt-2 text-3xl font-extrabold text-[#0B1628]">
                        {result.experience_score !== null ? `${result.experience_score}%` : 'N/A'}
                      </p>
                    </div>
                  </div>

                  <div className="rounded-xl bg-[#0B1628] p-4 text-xs text-[#CBD5E1] space-y-1">
                    <p className="font-mono text-white">{result.formula_note}</p>
                    <p>{result.readiness_breakdown?.note}</p>
                  </div>

                  {radarData.length > 0 && (
                    <div className="card-surface rounded-2xl p-6">
                      <h3 className="text-base font-bold text-[#0B1628]">Career Readiness Dimensions</h3>
                      <div className="mt-4 h-72 w-full">
                        <ResponsiveContainer width="100%" height="100%">
                          <RadarChart data={radarData}>
                            <PolarGrid />
                            <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 11, fill: '#334155' }} />
                            <PolarRadiusAxis domain={[0, 100]} />
                            <Radar dataKey="score" stroke="#1D63ED" fill="#1D63ED" fillOpacity={0.28} />
                            <Tooltip />
                          </RadarChart>
                        </ResponsiveContainer>
                      </div>
                    </div>
                  )}

                  {result.recommendations?.length > 0 && (
                    <div className="card-surface rounded-2xl p-6 space-y-3">
                      <h3 className="text-base font-bold text-[#0B1628]">Personalized Improvement Recommendations</h3>
                      <div className="space-y-2">
                        {result.recommendations.map((rec) => (
                          <div key={rec.skill_name} className="rounded-xl border border-[#E5EBF2] p-3.5 flex flex-wrap items-center justify-between gap-2">
                            <div>
                              <span className="text-sm font-bold text-[#0B1628]">{rec.skill_name}</span>
                              <span className="ml-2 text-xs text-[#64748B]">({rec.status})</span>
                              <p className="text-xs text-[#475569] mt-0.5">{rec.action}</p>
                            </div>
                            {rec.roadmap_link && (
                              <Link
                                to={`/careers/${result.career_slug}/months/${rec.roadmap_link.month_number}`}
                                className="rounded-lg bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D63ED]"
                              >
                                Month {rec.roadmap_link.month_number}: {rec.roadmap_link.month_title}
                              </Link>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          )
        )}

        {/* TAB 2: ACADEMIC SUBJECTS */}
        {tab === 'academic' && (
          <div className="space-y-6">
            <form onSubmit={handleSaveSubjectMark} className="card-surface rounded-2xl p-6 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-base font-bold text-[#0B1628]">Academic Subject Assessment</h2>
                <label className="inline-flex items-center gap-1.5 text-xs font-medium text-[#475569] cursor-pointer">
                  <input
                    type="checkbox"
                    checked={subjForm.is_custom}
                    onChange={(e) => setSubjForm({ ...subjForm, is_custom: e.target.checked, subject_name: '' })}
                  />
                  Enter custom subject
                </label>
              </div>

              <div className="grid gap-3 sm:grid-cols-4">
                <div>
                  <label className="block text-xs font-semibold text-[#334155]">Department</label>
                  <select
                    value={selectedDeptId}
                    onChange={(e) => setSelectedDeptId(e.target.value)}
                    className="mt-1 w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
                  >
                    {eduOptions.departments.map((d) => (
                      <option key={d.id} value={d.id}>{d.name}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-[#334155]">Subject Name</label>
                  {subjForm.is_custom ? (
                    <input
                      required
                      value={subjForm.subject_name}
                      onChange={(e) => setSubjForm({ ...subjForm, subject_name: e.target.value })}
                      placeholder="Custom subject name"
                      className="mt-1 w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
                    />
                  ) : (
                    <select
                      value={subjForm.subject_name}
                      onChange={(e) => setSubjForm({ ...subjForm, subject_name: e.target.value })}
                      className="mt-1 w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
                    >
                      {deptSubjects.map((s) => (
                        <option key={s.id} value={s.name}>{s.name}</option>
                      ))}
                    </select>
                  )}
                </div>

                <div>
                  <label className="block text-xs font-semibold text-[#334155]">Internal + External / Max</label>
                  <div className="mt-1 flex gap-1.5">
                    <input type="number" min="0" step="0.5" value={subjForm.internal_marks} onChange={(e) => setSubjForm({ ...subjForm, internal_marks: e.target.value })} className="w-full rounded-lg border border-[#DCE3EC] px-2 py-2 text-xs" title="Internal" />
                    <input type="number" min="0" step="0.5" value={subjForm.external_marks} onChange={(e) => setSubjForm({ ...subjForm, external_marks: e.target.value })} className="w-full rounded-lg border border-[#DCE3EC] px-2 py-2 text-xs" title="External" />
                    <input type="number" min="1" step="1" value={subjForm.max_marks} onChange={(e) => setSubjForm({ ...subjForm, max_marks: e.target.value })} className="w-full rounded-lg border border-[#DCE3EC] px-2 py-2 text-xs" title="Max" />
                  </div>
                </div>

                <div className="flex items-end">
                  <button type="submit" className="w-full inline-flex items-center justify-center gap-1 rounded-xl bg-[#1D63ED] px-4 py-2 text-sm font-semibold text-white cursor-pointer">
                    <Plus className="h-4 w-4" /> Save Marks
                  </button>
                </div>
              </div>
            </form>

            {academicData && (
              <div className="card-surface rounded-2xl p-6 space-y-5">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h3 className="text-base font-bold text-[#0B1628]">Entered Subject Scores</h3>
                    <p className="text-xs text-[#64748B]">
                      Strong: {academicData.strong_subjects.join(', ') || 'None yet'} • Weak (&lt;60%): {academicData.weak_subjects.join(', ') || 'None'}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-xs font-semibold uppercase text-[#64748B]">Overall Academic %</p>
                    <p className="text-3xl font-extrabold text-[#0B1628]">
                      {academicData.overall_academic_percentage !== null ? `${academicData.overall_academic_percentage}%` : '—'}
                    </p>
                  </div>
                </div>

                {academicData.items.length > 0 && (
                  <div className="h-56 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={academicData.items}>
                        <XAxis dataKey="subject_name" tick={{ fontSize: 11, fill: '#475569' }} />
                        <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#475569' }} />
                        <Tooltip />
                        <Bar dataKey="percentage" fill="#0891B2" radius={[6, 6, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                )}

                <div className="space-y-2">
                  {academicData.items.map((item) => (
                    <div key={item.id} className="flex items-center justify-between rounded-xl border border-[#E5EBF2] px-4 py-2.5 text-sm">
                      <div>
                        <span className="font-semibold text-[#0B1628]">{item.subject_name}</span>
                        <span className="ml-2 text-xs text-[#64748B]">
                          {item.total_marks} / {item.max_marks} ({item.percentage}%)
                        </span>
                      </div>
                      <button
                        type="button"
                        onClick={async () => {
                          await api.delete(`/scoring/academic/${item.id}`);
                          loadAcademic();
                        }}
                        className="text-[#94A3B8] hover:text-[#DC2626] cursor-pointer"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* TAB 3: MULTI-CAREER COMPARISON */}
        {tab === 'compare' && (
          <div className="space-y-4">
            <div className="card-surface rounded-2xl p-5 flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap gap-2">
                {[0, 1, 2].map((idx) => (
                  <select
                    key={idx}
                    value={compareSlugs[idx] || ''}
                    onChange={(e) => {
                      const next = [...compareSlugs];
                      next[idx] = e.target.value;
                      setCompareSlugs(next);
                    }}
                    className="rounded-xl border border-[#DCE3EC] bg-white px-3 py-2 text-xs font-semibold"
                  >
                    {careers.map((c) => (
                      <option key={c.slug} value={c.slug}>{c.career_title}</option>
                    ))}
                  </select>
                ))}
              </div>
              <button
                type="button"
                onClick={loadComparison}
                className="rounded-xl bg-[#1D63ED] px-4 py-2 text-xs font-semibold text-white cursor-pointer"
              >
                Compare Scores
              </button>
            </div>

            <div className="grid gap-4 md:grid-cols-3">
              {comparison.map((c) => (
                <div key={c.career_slug} className="card-surface rounded-2xl p-5 space-y-3">
                  <span className="text-[11px] font-bold uppercase text-[#0891B2]">{c.domain_name}</span>
                  <h3 className="text-lg font-bold text-[#0B1628]">{c.career_title}</h3>
                  <div className="flex items-center justify-between rounded-xl bg-[#F8FAFC] p-3">
                    <div>
                      <p className="text-[10px] uppercase text-[#64748B]">Skill Match</p>
                      <p className="text-xl font-extrabold text-[#1D63ED]">{c.skill_match_score ?? '—'}%</p>
                    </div>
                    <div>
                      <p className="text-[10px] uppercase text-[#64748B]">Readiness</p>
                      <p className="text-xl font-extrabold text-[#0B1628]">{c.career_readiness_score ?? '—'}%</p>
                    </div>
                  </div>
                  <p className="text-xs text-[#334155]"><strong>Matching:</strong> {c.matching_skills.join(', ') || 'None yet'}</p>
                  <p className="text-xs text-[#64748B]"><strong>Missing:</strong> {c.missing_skills.join(', ') || 'None'}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* TAB 4: SCORE HISTORY */}
        {tab === 'history' && (
          <div className="card-surface rounded-2xl p-6 space-y-3">
            <h2 className="text-base font-bold text-[#0B1628]">Historical Scoring Runs</h2>
            {history.length ? (
              history.map((h) => (
                <div key={h.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-[#E5EBF2] p-3.5 text-sm">
                  <div>
                    <p className="font-bold text-[#0B1628]">{h.career_title}</p>
                    <p className="text-xs text-[#64748B]">{h.formula_note}</p>
                  </div>
                  <div className="text-right">
                    <span className="rounded-full bg-[#EFF6FF] px-3 py-1 text-xs font-bold text-[#1D4ED8]">
                      Match: {h.skill_match_score ?? '—'}% • Readiness: {h.career_readiness_score ?? '—'}%
                    </span>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-sm text-[#64748B]">No scoring runs saved yet.</p>
            )}
          </div>
        )}

        {/* TAB 5: ADMIN CONTROLS */}
        {tab === 'admin' && (
          <div className="space-y-5">
            {adminMsg && (
              <div className="rounded-xl border border-[#A5F3FC] bg-[#ECFEFF] p-3 text-sm text-[#0E7490]">
                {adminMsg}
              </div>
            )}
            <div className="grid gap-5 md:grid-cols-2">
              <form onSubmit={(e) => handleAdminSubmit('domain', e)} className="card-surface rounded-2xl p-5 space-y-3">
                <h3 className="flex items-center gap-1.5 text-sm font-bold text-[#0B1628]">
                  <Award className="h-4 w-4 text-[#1D63ED]" /> Add Academic Domain
                </h3>
                <input required value={adminDomain.name} onChange={(e) => setAdminDomain({ ...adminDomain, name: e.target.value })} placeholder="Domain name (e.g. Biotechnology)" className="w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm" />
                <input value={adminDomain.skills} onChange={(e) => setAdminDomain({ ...adminDomain, skills: e.target.value })} placeholder="Skills (comma-separated)" className="w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm" />
                <button type="submit" className="rounded-xl bg-[#0B1628] px-4 py-2 text-xs font-semibold text-white cursor-pointer">Save Domain</button>
              </form>

              <form onSubmit={(e) => handleAdminSubmit('subject', e)} className="card-surface rounded-2xl p-5 space-y-3">
                <h3 className="text-sm font-bold text-[#0B1628]">Add Academic Subject</h3>
                <input required value={adminSubject.name} onChange={(e) => setAdminSubject({ ...adminSubject, name: e.target.value })} placeholder="Subject name" className="w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm" />
                <input value={adminSubject.domain_name} onChange={(e) => setAdminSubject({ ...adminSubject, domain_name: e.target.value })} placeholder="Domain name" className="w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm" />
                <button type="submit" className="rounded-xl bg-[#0B1628] px-4 py-2 text-xs font-semibold text-white cursor-pointer">Save Subject</button>
              </form>
            </div>

            <form onSubmit={(e) => handleAdminSubmit('profile', e)} className="card-surface rounded-2xl p-5 space-y-3">
              <h3 className="text-sm font-bold text-[#0B1628]">Add / Update Career Scoring Profile</h3>
              <div className="grid gap-3 sm:grid-cols-3">
                <input required value={adminProfile.slug} onChange={(e) => setAdminProfile({ ...adminProfile, slug: e.target.value })} placeholder="Slug (e.g. robotics-engineer)" className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm" />
                <input required value={adminProfile.career_title} onChange={(e) => setAdminProfile({ ...adminProfile, career_title: e.target.value })} placeholder="Title (e.g. Robotics Engineer)" className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm" />
                <input value={adminProfile.domain_name} onChange={(e) => setAdminProfile({ ...adminProfile, domain_name: e.target.value })} placeholder="Domain" className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm" />
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                <input required value={adminProfile.required_skills} onChange={(e) => setAdminProfile({ ...adminProfile, required_skills: e.target.value })} placeholder="Required skills (comma-separated)" className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm" />
                <input value={adminProfile.preferred_skills} onChange={(e) => setAdminProfile({ ...adminProfile, preferred_skills: e.target.value })} placeholder="Preferred skills (comma-separated)" className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm" />
              </div>
              <div className="flex flex-wrap items-center gap-3">
                <input type="number" step="0.05" min="0" max="1" value={adminProfile.required_weight} onChange={(e) => setAdminProfile({ ...adminProfile, required_weight: e.target.value })} className="w-28 rounded-xl border border-[#DCE3EC] px-3 py-2 text-xs" title="Required Weight" />
                <input type="number" step="0.05" min="0" max="1" value={adminProfile.preferred_weight} onChange={(e) => setAdminProfile({ ...adminProfile, preferred_weight: e.target.value })} className="w-28 rounded-xl border border-[#DCE3EC] px-3 py-2 text-xs" title="Preferred Weight" />
                <button type="submit" className="rounded-xl bg-[#1D63ED] px-5 py-2 text-xs font-semibold text-white cursor-pointer">Save Career Profile</button>
              </div>
            </form>
          </div>
        )}
      </div>
    </section>
  );
}
