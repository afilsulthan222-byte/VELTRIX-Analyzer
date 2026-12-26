import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BookOpen,
  Bot,
  CheckCircle2,
  ClipboardCheck,
  FileSearch,
  FileText,
  GitCompareArrows,
  Layers,
  Lock,
  ShieldCheck,
  Target,
  Trash2,
  UserCheck,
} from 'lucide-react';
import { Button } from '../components/Button';
import { VelaMascot } from '../components/VelaMascot';
import { ScoringSimulator } from '../components/ScoringSimulator';
import { useVela } from '../context/VelaContext';
import { api } from '../services/api';
import heroImage from '../assets/images/hero_veltrix_workspace.jpg';
import architectureImage from '../assets/images/purpose_skill_architecture.jpg';

const CAPABILITIES = [
  {
    icon: FileText,
    title: 'Resume Builder',
    phase: 'Phase 5',
    to: '/resume-builder',
    desc: 'Structured forms for personal details, education, skills, projects, experience, and certifications with live preview and PDF download.',
  },
  {
    icon: FileSearch,
    title: 'Resume Analyser',
    phase: 'Phase 6',
    to: '/resume-analyser',
    desc: 'Upload PDF or DOCX files parsed by PyMuPDF and python-docx. Shows exact supporting text for every detected skill and flags unreadable files.',
  },
  {
    icon: GitCompareArrows,
    title: 'Job Matching',
    phase: 'Phase 7',
    to: '/job-matching',
    desc: 'Paste a job description to extract required and preferred skills using text cleaning, regex, and our curated synonym dictionary.',
  },
  {
    icon: Target,
    title: 'Skill Gap Analysis',
    phase: 'Phase 8',
    to: '/skill-gap',
    desc: 'Every skill is classified as Found, Unverified, or Missing with a clear reason and prioritized next step to close the gap.',
  },
  {
    icon: BookOpen,
    title: 'Learning Roadmap',
    phase: 'Phase 9',
    to: '/learning-roadmap',
    desc: 'Curated resources with title, provider, level, topic, and completion tracking. URLs are marked unverified until manually checked.',
  },
  {
    icon: Bot,
    title: 'VELA Guide',
    phase: 'Phase 10',
    to: '/dashboard',
    desc: 'An original friendly blue robot in a collapsible right-side panel. Uses a deterministic state machine to guide navigation and resume details.',
  },
];

const SECURITY_ITEMS = [
  {
    icon: Lock,
    title: 'Hashed Passwords & Env Secrets',
    desc: 'Salted password hashing with Argon2; all secrets stay in .env outside Git.',
  },
  {
    icon: ClipboardCheck,
    title: 'Validated Uploads Only',
    desc: 'Strict PDF/DOCX file type and size checks. Uploaded documents are never executed.',
  },
  {
    icon: UserCheck,
    title: 'Per-User Data Isolation',
    desc: 'Every database query scopes records to the authenticated owner.',
  },
  {
    icon: Trash2,
    title: 'Consent & Account Deletion',
    desc: 'Explicit consent before storing personal data, plus full deletion controls.',
  },
];

const PHASES = [
  { id: 1, title: 'Architecture & folder structure', status: 'done' },
  { id: 2, title: 'React setup & landing page', status: 'done' },
  { id: 3, title: 'FastAPI backend & health endpoint', status: 'next' },
  { id: 4, title: 'Database, auth & profile', status: 'planned' },
  { id: 5, title: 'Resume builder', status: 'planned' },
  { id: 6, title: 'Resume upload & processing', status: 'planned' },
  { id: 7, title: 'Job analysis & matching', status: 'planned' },
  { id: 8, title: 'Skill gaps & scoring', status: 'planned' },
  { id: 9, title: 'Learning recommendations', status: 'planned' },
  { id: 10, title: 'VELA chatbot', status: 'planned' },
  { id: 11, title: 'Dashboard integration', status: 'planned' },
  { id: 12, title: 'Testing & documentation', status: 'planned' },
];

export function LandingPage() {
  const { openVela } = useVela();
  const [liveRoadmap, setLiveRoadmap] = useState(null);

  useEffect(() => {
    api.get('/project-roadmap').then(({ data }) => setLiveRoadmap(data)).catch(() => {});
  }, []);

  const displayedPhases = liveRoadmap?.phases?.length
    ? liveRoadmap.phases.map((p) => ({
        id: p.phase_number,
        title: p.title,
        status: p.status,
        pct: p.progress_pct,
      }))
    : PHASES.map((p) => ({ id: p.id, title: p.title, status: p.status.toUpperCase(), pct: null }));

  return (
    <div>
      {/* Hero Section */}
      <section className="bg-navy-grid text-white">
        <div className="mx-auto grid max-w-6xl items-center gap-12 px-4 py-16 sm:px-6 md:py-24 lg:grid-cols-12 lg:px-8">
          <div className="lg:col-span-7">
            <div className="inline-flex items-center gap-2 rounded-full border border-[#22D3EE]/30 bg-[#0B1628]/80 px-3.5 py-1.5 text-xs font-semibold text-[#67E8F9]">
              <ShieldCheck className="h-4 w-4 text-[#22D3EE]" />
              LangGraph 6-Agent Workflow • Offline Fallback Included
            </div>

            <h1 className="mt-6 text-4xl font-extrabold leading-[1.1] tracking-tight sm:text-5xl lg:text-[54px]">
              Beyond Resumes.
              <span className="block bg-gradient-to-r from-[#60A5FA] to-[#22D3EE] bg-clip-text text-transparent">
                Towards Real Potential.
              </span>
            </h1>

            <p className="mt-5 max-w-xl text-base leading-relaxed text-[#CBD5E1] sm:text-lg">
              VELTRIX helps students build evidence-backed resumes, analyse job descriptions,
              verify skills through practical questions, and follow a personalised learning
              roadmap — orchestrated by LangGraph with an explicit offline fallback mode.
            </p>

            <div className="mt-8 flex flex-wrap items-center gap-3.5">
              <Button to="/careers" variant="primary" size="lg">
                Explore 20 Careers
                <ArrowRight className="h-4 w-4" />
              </Button>
              <Button to="/resume-builder" variant="ghostLight" size="lg">
                Build My Resume
              </Button>
              <a
                href="#scoring"
                className="px-2 py-2 text-sm font-medium text-[#BAE6FD] underline-offset-4 hover:underline"
              >
                See scoring formula
              </a>
            </div>

            <div className="mt-8 flex flex-wrap items-center gap-x-6 gap-y-2 text-xs text-[#94A3B8]">
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-[#22D3EE]" />
                No AI API key needed
              </span>
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-[#22D3EE]" />
                Never invents skills
              </span>
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-[#22D3EE]" />
                Shows exact evidence
              </span>
            </div>
          </div>

          <div className="lg:col-span-5">
            <div className="relative">
              <div className="overflow-hidden rounded-2xl border border-white/15 bg-[#0B1628] shadow-2xl">
                <img
                  src={heroImage}
                  alt="Clean navy-lit VELTRIX engineering workspace"
                  className="aspect-[4/3] w-full object-cover"
                />
                <div className="border-t border-white/10 bg-[#0B1628]/95 p-4">
                  <div className="flex items-center justify-between gap-3">
                    <div>
                      <p className="text-[11px] font-semibold uppercase tracking-wider text-[#22D3EE]">
                        Sample Output Rules
                      </p>
                      <p className="mt-0.5 text-sm font-semibold text-white">
                        Found (1) • Unverified (0.5) • Missing (0)
                      </p>
                    </div>
                    <span className="rounded-lg bg-[#1D63ED]/25 px-2.5 py-1 text-xs font-semibold text-[#93C5FD] whitespace-nowrap">
                      80 / 20
                    </span>
                  </div>
                </div>

                <button
                  type="button"
                  onClick={openVela}
                  className="mt-6 inline-flex items-center gap-2 rounded-xl bg-[#1D63ED] px-5 py-2.5 text-sm font-semibold text-white hover:bg-[#1752C9] cursor-pointer"
                >
                  Open VELA Companion
                  <ArrowRight className="h-4 w-4" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Capabilities Grid */}
      <section id="how-it-works" className="bg-[#F4F6F9] py-20">
        <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl">
            <span className="text-xs font-bold uppercase tracking-[0.12em] text-[#1D63ED]">
              Platform Modules
            </span>
            <h2 className="mt-2 text-3xl font-extrabold tracking-tight text-[#0B1628] sm:text-4xl">
              Every module built with one clear responsibility
            </h2>
            <p className="mt-3 text-[15px] leading-relaxed text-[#475569]">
              Instead of sending resumes to an opaque LLM API, VELTRIX separates parsing,
              matching, scoring, gap analysis, recommendations, and VELA into clean,
              testable Python modules.
            </p>
          </div>

          <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {CAPABILITIES.map(({ icon: Icon, title, to, desc }) => (
              <div
                key={title}
                className="card-surface flex h-full flex-col rounded-2xl p-6 transition-transform duration-150 hover:-translate-y-0.5"
              >
                <div className="flex items-center justify-between">
                  <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#EFF6FF] text-[#1D63ED]">
                    <Icon className="h-5 w-5" />
                  </div>
                  <span className="rounded-full bg-[#ECFEFF] px-2.5 py-1 text-[11px] font-semibold text-[#0E7490]">
                    Built
                  </span>
                </div>
                <h3 className="mt-5 text-lg font-bold text-[#0B1628]">{title}</h3>
                <p className="mt-2 flex-1 text-sm leading-relaxed text-[#475569]">
                  {desc}
                </p>
                <Link
                  to={to}
                  className="mt-5 inline-flex items-center gap-1.5 text-sm font-semibold text-[#1D63ED] hover:text-[#1752C9]"
                >
                  View module plan
                  <ArrowRight className="h-4 w-4" />
                </Link>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Architecture & Evidence Split */}
      <section className="bg-white py-20">
        <div className="mx-auto grid max-w-6xl items-center gap-12 px-4 sm:px-6 lg:grid-cols-12 lg:px-8">
          <div className="lg:col-span-5">
            <div className="overflow-hidden rounded-2xl border border-[#DCE3EC] bg-[#F4F6F9] shadow-lg">
              <img
                src={architectureImage}
                alt="Structured geometric glass blocks representing modular skill architecture"
                className="aspect-[4/3] w-full object-cover"
              />
            </div>
          </div>

          <div className="lg:col-span-7">
            <div className="inline-flex items-center gap-2 rounded-full bg-[#ECFEFF] px-3 py-1 text-xs font-semibold text-[#0E7490]">
              <Layers className="h-3.5 w-3.5" />
              Evidence-First Extraction
            </div>
            <h2 className="mt-4 text-3xl font-extrabold tracking-tight text-[#0B1628] sm:text-4xl">
              Listing a skill is not the same as proving it
            </h2>
            <p className="mt-4 text-[15px] leading-relaxed text-[#475569]">
              Our Python analyser reads PDFs and DOCX files cleanly, checks supporting
              context inside your projects, experience, and certifications, and shows the
              exact sentence behind each match. If a file has no readable text, VELTRIX
              tells you honestly instead of guessing.
            </p>

            <div className="mt-7 grid gap-4 sm:grid-cols-3">
              <div className="rounded-xl border border-[#A5F3FC] bg-[#ECFEFF] p-4">
                <p className="text-sm font-bold text-[#0E7490]">Found = 1</p>
                <p className="mt-1 text-xs leading-relaxed text-[#155E75]">
                  Skill appears with evidence in a project, experience, or certification.
                </p>
              </div>
              <div className="rounded-xl border border-[#BFDBFE] bg-[#EFF6FF] p-4">
                <p className="text-sm font-bold text-[#1D4ED8]">Unverified = 0.5</p>
                <p className="mt-1 text-xs leading-relaxed text-[#1E40AF]">
                  Skill is listed in a skills section without supporting evidence.
                </p>
              </div>
              <div className="rounded-xl border border-[#CBD5E1] bg-[#F8FAFC] p-4">
                <p className="text-sm font-bold text-[#334155]">Missing = 0</p>
                <p className="mt-1 text-xs leading-relaxed text-[#475569]">
                  Skill is not detected anywhere in the parsed resume text.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Transparent Scoring Rules + Interactive Sample Calculator */}
      <section id="scoring" className="bg-[#F4F6F9] py-20">
        <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl mb-10">
            <span className="text-xs font-bold uppercase tracking-[0.12em] text-[#1D63ED]">
              Scoring Transparency
            </span>
            <h2 className="mt-2 text-3xl font-extrabold tracking-tight text-[#0B1628] sm:text-4xl">
              Try the exact formula before you even upload a resume
            </h2>
            <p className="mt-3 text-[15px] leading-relaxed text-[#475569]">
              Final compatibility = <strong>80% × required average + 20% × preferred average</strong>.
              If one group is empty, the other counts for 100%. If both are empty, no
              score is shown.
            </p>
          </div>

          <ScoringSimulator />
        </div>
      </section>

      {/* Meet VELA */}
      <section id="vela" className="bg-white py-20">
        <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
          <div className="card-surface overflow-hidden rounded-3xl p-8 sm:p-10 lg:p-12">
            <div className="grid items-center gap-10 lg:grid-cols-12">
              <div className="flex flex-col items-center justify-center rounded-2xl bg-[#F4F6F9] p-8 lg:col-span-4">
                <VelaMascot size={156} />
                <span className="mt-4 inline-flex items-center rounded-full border border-[#BFDBFE] bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D4ED8]">
                  VELA • Rule-Based Assistant
                </span>
              </div>

              <div className="lg:col-span-8">
                <span className="text-xs font-bold uppercase tracking-[0.12em] text-[#0891B2]">
                  Live Python Finite-State Machine
                </span>
                <h2 className="mt-2 text-3xl font-extrabold tracking-tight text-[#0B1628]">
                  Meet VELA — your friendly state-machine career guide
                </h2>
                <p className="mt-3 text-[15px] leading-relaxed text-[#475569]">
                  VELA lives in a collapsible right-side panel inside the app. Built with a
                  transparent Python <strong>finite state machine</strong> (never an external
                  LLM), VELA helps you navigate pages, collects structured resume details
                  through simple prompts, and guides your next skill improvements.
                </p>

                <div className="mt-6 grid gap-3 sm:grid-cols-3">
                  <div className="rounded-xl bg-[#F4F6F9] p-4">
                    <p className="text-sm font-bold text-[#0B1628]">Guided Navigation</p>
                    <p className="mt-1 text-xs text-[#475569]">
                      Jumps you to the right section based on clear keyword rules.
                    </p>
                  </div>
                  <div className="rounded-xl bg-[#F4F6F9] p-4">
                    <p className="text-sm font-bold text-[#0B1628]">Resume Intake Q&A</p>
                    <p className="mt-1 text-xs text-[#475569]">
                      Collects education, skills, and project bullets step by step.
                    </p>
                  </div>
                  <div className="rounded-xl bg-[#F4F6F9] p-4">
                    <p className="text-sm font-bold text-[#0B1628]">Skill Coaching</p>
                    <p className="mt-1 text-xs text-[#475569]">
                      Points directly to your highest-priority Missing or Unverified skills.
                    </p>
                  </div>
                </div>

                <button
                  type="button"
                  onClick={openVela}
                  className="mt-6 inline-flex items-center gap-2 rounded-xl bg-[#1D63ED] px-5 py-2.5 text-sm font-semibold text-white hover:bg-[#1752C9] cursor-pointer"
                >
                  Open VELA Companion
                  <ArrowRight className="h-4 w-4" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Security & Privacy */}
      <section className="bg-[#0B1628] py-16 text-white">
        <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-xl">
            <span className="text-xs font-bold uppercase tracking-[0.12em] text-[#22D3EE]">
              Security & Privacy
            </span>
            <h2 className="mt-2 text-2xl font-extrabold sm:text-3xl">
              Designed for student data safety from day one
            </h2>
          </div>

          <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            {SECURITY_ITEMS.map(({ icon: Icon, title, desc }) => (
              <div
                key={title}
                className="rounded-2xl border border-white/10 bg-[#12233D]/70 p-5"
              >
                <Icon className="h-5 w-5 text-[#22D3EE]" />
                <h3 className="mt-3 text-sm font-bold text-white">{title}</h3>
                <p className="mt-1.5 text-xs leading-relaxed text-[#CBD5E1]">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Honest 12-Phase Build Roadmap */}
      <section id="roadmap" className="bg-[#F4F6F9] py-20">
        <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <span className="text-xs font-bold uppercase tracking-[0.12em] text-[#1D63ED]">
                Build Progress
              </span>
              <h2 className="mt-2 text-3xl font-extrabold tracking-tight text-[#0B1628]">
                12-Phase Interactive Roadmap
              </h2>
            </div>
            <Link
              to="/build-roadmap"
              className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#1D63ED] hover:underline"
            >
              {liveRoadmap
                ? `${liveRoadmap.overall_progress_pct}% complete • Open tracker`
                : 'Open interactive tracker'}
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>

          <div className="mt-10 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {displayedPhases.map((phase) => {
              const isDone = phase.status === 'DONE';
              const isActive = phase.status === 'IN PROGRESS' || phase.status === 'NEXT';

              return (
                <Link
                  key={phase.id}
                  to={`/build-roadmap?phase=${phase.id}`}
                  className={`flex items-center justify-between rounded-xl border px-4 py-3.5 transition hover:-translate-y-0.5 hover:shadow-sm ${
                    isDone
                      ? 'border-[#A5F3FC] bg-white hover:border-[#0891B2]'
                      : isActive
                      ? 'border-[#1D63ED] bg-[#EFF6FF]'
                      : 'border-[#E2E8F0] bg-white/80 hover:border-[#93C5FD]'
                  }`}
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <span
                      className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-lg text-xs font-bold ${
                        isDone
                          ? 'bg-[#0891B2] text-white'
                          : isActive
                          ? 'bg-[#1D63ED] text-white'
                          : 'bg-[#E2E8F0] text-[#475569]'
                      }`}
                    >
                      {phase.id}
                    </span>
                    <span className="truncate text-sm font-medium text-[#0B1628]">
                      {phase.title}
                    </span>
                  </div>
                  <span
                    className={`ml-2 shrink-0 rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide ${
                      isDone
                        ? 'bg-[#ECFEFF] text-[#0E7490]'
                        : isActive
                        ? 'bg-white text-[#1D63ED]'
                        : 'bg-[#F1F5F9] text-[#64748B]'
                    }`}
                  >
                    {phase.status}
                  </span>
                </Link>
              );
            })}
          </div>
        </div>
      </section>
    </div>
  );
}
