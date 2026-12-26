import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BarChart3,
  BrainCircuit,
  Briefcase,
  Cloud,
  Code2,
  Coffee,
  Cpu,
  Database,
  GitCompareArrows,
  Layers,
  Layout,
  MessageSquareCode,
  Network,
  Palette,
  Search,
  Server,
  ShieldCheck,
  Smartphone,
  Sparkles,
  TabletSmartphone,
  Terminal,
  Wand2,
  Workflow,
} from 'lucide-react';
import { api, extractErrorMessage } from '../../services/api';

const ICON_MAP = {
  BrainCircuit,
  BarChart3,
  Layout,
  Server,
  Layers,
  Code2,
  Sparkles,
  Cpu,
  Network,
  Wand2,
  MessageSquareCode,
  Cloud,
  Workflow,
  ShieldCheck,
  Palette,
  Smartphone,
  TabletSmartphone,
  Terminal,
  Coffee,
  Database,
  Briefcase,
};

const CATEGORIES = [
  'All Careers',
  'Development',
  'Data Science',
  'Artificial Intelligence',
  'Cloud & DevOps',
  'Cybersecurity',
  'Design',
];

const DIFFICULTY_STYLES = {
  Beginner: 'bg-[#ECFEFF] text-[#0E7490] border-[#A5F3FC]',
  Intermediate: 'bg-[#EFF6FF] text-[#1D4ED8] border-[#BFDBFE]',
  Advanced: 'bg-[#F8FAFC] text-[#334155] border-[#CBD5E1]',
};

export function ExploreCareersPage() {
  const [careers, setCareers] = useState([]);
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('All Careers');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Recommendation engine panel
  const [recOpen, setRecOpen] = useState(false);
  const [recSkills, setRecSkills] = useState('');
  const [recInterests, setRecInterests] = useState('');
  const [recEdu, setRecEdu] = useState('B.Tech CSE AI & DS');
  const [recs, setRecs] = useState(null);
  const [recLoading, setRecLoading] = useState(false);

  async function loadCareers(qVal = search, catVal = category) {
    setError('');
    try {
      const params = {};
      if (qVal.trim()) params.q = qVal.trim();
      if (catVal && catVal !== 'All Careers') params.category = catVal;
      const { data } = await api.get('/careers', { params });
      setCareers(data.items || []);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadCareers(search, category);
  }, [category]);

  async function handleRecommend(e) {
    e.preventDefault();
    setRecLoading(true);
    setError('');
    try {
      const { data } = await api.post('/careers/recommendations', {
        skills: recSkills.split(',').map((s) => s.trim()).filter(Boolean),
        interests: recInterests.split(',').map((s) => s.trim()).filter(Boolean),
        education: recEdu,
      });
      setRecs(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setRecLoading(false);
    }
  }

  return (
    <section className="bg-[#F4F6F9] py-10 min-h-[calc(100vh-140px)]">
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8 space-y-6">
        {/* Header */}
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">
              Multi-Career Intelligence
            </span>
            <h1 className="mt-1 text-3xl font-extrabold tracking-tight text-[#0B1628]">
              Explore Careers
            </h1>
            <p className="mt-1 text-sm text-[#475569]">
              Browse 20 structured tech careers, each with its own unique 12-month roadmap and hands-on projects.
            </p>
          </div>
          <div className="flex flex-wrap gap-2.5">
            <button
              type="button"
              onClick={() => setRecOpen((v) => !v)}
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#1D63ED] px-4 py-2 text-xs font-semibold text-white hover:bg-[#1752C9] cursor-pointer"
            >
              <Sparkles className="h-4 w-4" />
              {recOpen ? 'Hide Recommendations' : 'Recommend Careers for Me'}
            </button>
            <Link
              to="/careers/compare"
              className="inline-flex items-center gap-1.5 rounded-xl border border-[#DCE3EC] bg-white px-4 py-2 text-xs font-semibold text-[#0B1628] hover:border-[#1D63ED]"
            >
              <GitCompareArrows className="h-4 w-4" />
              Compare Two Careers
            </Link>
          </div>
        </div>

        {/* Personalized Career Recommendation Engine */}
        {recOpen && (
          <div className="card-surface rounded-2xl p-6 space-y-4">
            <h2 className="text-base font-bold text-[#0B1628]">
              Personalized Career Recommendation Engine
            </h2>
            <p className="text-xs text-[#64748B]">
              Deterministic match calculation using your existing skills, interests, education, and saved resume (zero random scores).
            </p>
            <form onSubmit={handleRecommend} className="grid gap-3 sm:grid-cols-4">
              <input
                value={recSkills}
                onChange={(e) => setRecSkills(e.target.value)}
                placeholder="Skills (e.g. Python, SQL, React)"
                className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
              />
              <input
                value={recInterests}
                onChange={(e) => setRecInterests(e.target.value)}
                placeholder="Interests (e.g. Data Science, AI)"
                className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
              />
              <input
                value={recEdu}
                onChange={(e) => setRecEdu(e.target.value)}
                placeholder="Education (e.g. B.Tech CSE)"
                className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
              />
              <button
                type="submit"
                disabled={recLoading}
                className="rounded-xl bg-[#0B1628] px-4 py-2 text-sm font-semibold text-white hover:bg-[#12233D] cursor-pointer"
              >
                {recLoading ? 'Calculating…' : 'Find Best Matches'}
              </button>
            </form>

            {recs?.recommendations && (
              <div className="grid gap-3 pt-2 md:grid-cols-3">
                {recs.recommendations.slice(0, 3).map((r) => (
                  <Link
                    key={r.id}
                    to={`/careers/${r.slug}`}
                    className="rounded-xl border border-[#BFDBFE] bg-[#EFF6FF]/60 p-4 hover:border-[#1D63ED] transition"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-sm font-bold text-[#0B1628]">{r.title}</span>
                      <span className="rounded-full bg-[#1D63ED] px-2.5 py-0.5 text-[11px] font-bold text-white">
                        {r.match_percentage}%
                      </span>
                    </div>
                    <p className="mt-1.5 text-xs text-[#334155]">{r.explanation}</p>
                    <p className="mt-2 text-[11px] font-semibold text-[#64748B]">
                      Effort: {r.learning_effort} • Missing: {r.missing_skills.slice(0, 3).join(', ') || 'None'}
                    </p>
                  </Link>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Search & Filters */}
        <div className="card-surface rounded-2xl p-4 space-y-3">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              loadCareers(search, category);
            }}
            className="flex gap-2"
          >
            <div className="relative flex-1">
              <Search className="absolute left-3.5 top-2.5 h-4 w-4 text-[#94A3B8]" />
              <input
                value={search}
                onChange={(e) => {
                  setSearch(e.target.value);
                  loadCareers(e.target.value, category);
                }}
                placeholder="Search careers (e.g. Data Scientist, AI Engineer, React, Cloud)…"
                className="w-full rounded-xl border border-[#DCE3EC] pl-10 pr-4 py-2 text-sm outline-none focus:border-[#1D63ED]"
              />
            </div>
          </form>

          <div className="flex flex-wrap gap-2">
            {CATEGORIES.map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setCategory(cat)}
                className={`rounded-full border px-3.5 py-1 text-xs font-semibold transition cursor-pointer ${
                  category === cat
                    ? 'border-[#1D63ED] bg-[#1D63ED] text-white'
                    : 'border-[#DCE3EC] bg-white text-[#475569] hover:border-[#1D63ED]'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        {error && (
          <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-4 text-sm text-[#991B1B]">
            {error}
          </div>
        )}

        {loading ? (
          <div className="py-12 text-center text-sm text-[#64748B]">Loading careers…</div>
        ) : careers.length === 0 ? (
          <div className="card-surface rounded-2xl p-8 text-center text-sm text-[#64748B]">
            No careers matched your search. Try clearing filters.
          </div>
        ) : (
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {careers.map((c) => {
              const Icon = ICON_MAP[c.icon] || Briefcase;
              return (
                <div
                  key={c.id}
                  className="card-surface flex flex-col rounded-2xl p-6 transition hover:-translate-y-0.5"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#EFF6FF] text-[#1D63ED]">
                      <Icon className="h-5 w-5" />
                    </div>
                    <span
                      className={`rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${
                        DIFFICULTY_STYLES[c.difficulty] || DIFFICULTY_STYLES.Intermediate
                      }`}
                    >
                      {c.difficulty}
                    </span>
                  </div>

                  <p className="mt-4 text-[11px] font-bold uppercase tracking-wider text-[#0891B2]">
                    {c.category} • {c.estimated_duration}
                  </p>
                  <h2 className="mt-1 text-lg font-bold text-[#0B1628]">{c.title}</h2>
                  <p className="mt-2 flex-1 text-sm leading-relaxed text-[#475569]">
                    {c.description}
                  </p>

                  <div className="mt-4 flex flex-wrap gap-1.5">
                    {(c.required_skills || []).slice(0, 4).map((sk) => (
                      <span
                        key={sk}
                        className="rounded-md bg-[#F1F5F9] px-2 py-0.5 text-[11px] font-medium text-[#334155]"
                      >
                        {sk}
                      </span>
                    ))}
                  </div>

                  <Link
                    to={`/careers/${c.slug}`}
                    className="mt-5 inline-flex items-center justify-center gap-1.5 rounded-xl bg-[#0B1628] px-4 py-2.5 text-xs font-semibold text-white hover:bg-[#1D63ED] transition"
                  >
                    Explore Career
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </section>
  );
}
