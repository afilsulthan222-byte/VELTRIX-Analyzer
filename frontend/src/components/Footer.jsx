import { Link } from 'react-router-dom';
import { ShieldCheck } from 'lucide-react';
import { VeltrixLogo } from './VeltrixLogo';

export function Footer() {
  return (
    <footer className="bg-[#07101F] text-white border-t border-white/10">
      <div className="mx-auto max-w-6xl px-4 py-14 sm:px-6 lg:px-8">
        <div className="grid gap-10 md:grid-cols-4">
          <div className="md:col-span-2">
            <VeltrixLogo tone="light" />
            <p className="mt-3 max-w-sm text-sm leading-relaxed text-[#94A3B8]">
              Beyond Resumes. Towards Real Potential. A transparent, deterministic
              career intelligence and skill gap analysis platform built with zero
              external AI or LLM APIs.
            </p>
            <div className="mt-5 inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-xs font-medium text-[#BAE6FD]">
              <ShieldCheck className="h-4 w-4 text-[#22D3EE]" />
              Runs locally • No AI API keys required
            </div>
          </div>

          <div>
            <h3 className="text-xs font-semibold uppercase tracking-[0.1em] text-[#94A3B8]">
              Platform
            </h3>
            <ul className="mt-4 space-y-2.5 text-sm text-[#CBD5E1]">
              <li>
                <a href="/#how-it-works" className="hover:text-[#22D3EE] transition-colors">
                  Capabilities
                </a>
              </li>
              <li>
                <a href="/#scoring" className="hover:text-[#22D3EE] transition-colors">
                  Scoring Rules
                </a>
              </li>
              <li>
                <a href="/#vela" className="hover:text-[#22D3EE] transition-colors">
                  Meet VELA
                </a>
              </li>
              <li>
                <Link to="/build-roadmap" className="hover:text-[#22D3EE] transition-colors">
                  12-Phase Roadmap
                </Link>
              </li>
            </ul>
          </div>

          <div>
            <h3 className="text-xs font-semibold uppercase tracking-[0.1em] text-[#94A3B8]">
              Planned Routes
            </h3>
            <ul className="mt-4 space-y-2.5 text-sm text-[#CBD5E1]">
              <li>
                <Link to="/dashboard" className="hover:text-[#22D3EE] transition-colors">
                  Dashboard (Phase 11)
                </Link>
              </li>
              <li>
                <Link to="/resume-builder" className="hover:text-[#22D3EE] transition-colors">
                  Resume Builder (Phase 5)
                </Link>
              </li>
              <li>
                <Link to="/resume-analyser" className="hover:text-[#22D3EE] transition-colors">
                  Resume Analyser (Phase 6)
                </Link>
              </li>
              <li>
                <Link to="/learning-roadmap" className="hover:text-[#22D3EE] transition-colors">
                  Learning Roadmap (Phase 9)
                </Link>
              </li>
            </ul>
          </div>
        </div>

        <div className="mt-12 flex flex-col gap-2 border-t border-white/10 pt-6 text-xs text-[#64748B] sm:flex-row sm:items-center sm:justify-between">
          <p>VELTRIX • B.Tech CSE (AI & DS) Internship Project</p>
          <p>Full-Stack App Built • Install Python 3.11+ to launch FastAPI</p>
        </div>
      </div>
    </footer>
  );
}
