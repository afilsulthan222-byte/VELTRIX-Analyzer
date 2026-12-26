import { useState } from 'react';
import { Calculator, Info, RotateCcw } from 'lucide-react';

const STATUS_VALUES = {
  Found: 1,
  Unverified: 0.5,
  Missing: 0,
};

const STATUS_STYLES = {
  Found: 'bg-[#ECFEFF] text-[#0E7490] border-[#A5F3FC]',
  Unverified: 'bg-[#EFF6FF] text-[#1D4ED8] border-[#BFDBFE]',
  Missing: 'bg-[#F8FAFC] text-[#475569] border-[#CBD5E1]',
};

const INITIAL_SKILLS = [
  { id: 'python', name: 'Python', group: 'required', status: 'Found' },
  { id: 'sql', name: 'SQL', group: 'required', status: 'Found' },
  { id: 'fastapi', name: 'FastAPI', group: 'required', status: 'Unverified' },
  { id: 'git', name: 'Git', group: 'required', status: 'Missing' },
  { id: 'docker', name: 'Docker', group: 'preferred', status: 'Unverified' },
  { id: 'pytest', name: 'pytest', group: 'preferred', status: 'Found' },
];

const STATUS_ORDER = ['Found', 'Unverified', 'Missing'];

function nextStatus(current) {
  const idx = STATUS_ORDER.indexOf(current);
  return STATUS_ORDER[(idx + 1) % STATUS_ORDER.length];
}

function groupAverage(items) {
  if (items.length === 0) return null;
  const total = items.reduce((sum, item) => sum + STATUS_VALUES[item.status], 0);
  return total / items.length;
}

/**
 * Interactive illustrative calculator demonstrating the exact VELTRIX scoring rules
 * from AGENTS.md. Strictly labelled as sample data — no backend processing is faked.
 */
export function ScoringSimulator() {
  const [skills, setSkills] = useState(INITIAL_SKILLS);
  const [includePreferred, setIncludePreferred] = useState(true);
  const [includeRequired, setIncludeRequired] = useState(true);

  const requiredSkills = includeRequired
    ? skills.filter((s) => s.group === 'required')
    : [];
  const preferredSkills = includePreferred
    ? skills.filter((s) => s.group === 'preferred')
    : [];

  const reqAvg = groupAverage(requiredSkills);
  const prefAvg = groupAverage(preferredSkills);

  let finalScore = null;
  let formulaNote = 'Both required and preferred groups are empty — no score shown.';

  if (reqAvg !== null && prefAvg !== null) {
    finalScore = (0.8 * reqAvg + 0.2 * prefAvg) * 100;
    formulaNote = `0.80 × ${(reqAvg * 100).toFixed(1)}% + 0.20 × ${(prefAvg * 100).toFixed(1)}%`;
  } else if (reqAvg !== null) {
    finalScore = reqAvg * 100;
    formulaNote = `Preferred group empty → Required counts for 100%`;
  } else if (prefAvg !== null) {
    finalScore = prefAvg * 100;
    formulaNote = `Required group empty → Preferred counts for 100%`;
  }

  function handleCycle(id) {
    setSkills((prev) =>
      prev.map((item) =>
        item.id === id ? { ...item, status: nextStatus(item.status) } : item
      )
    );
  }

  function handleReset() {
    setSkills(INITIAL_SKILLS);
    setIncludeRequired(true);
    setIncludePreferred(true);
  }

  return (
    <div className="card-surface rounded-2xl p-6 sm:p-8">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E5EBF2] pb-4">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#EFF6FF] text-[#1D63ED]">
            <Calculator className="h-5 w-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-[#0B1628]">
              Interactive Scoring Formula Demo
            </h3>
            <p className="text-xs text-[#64748B]">
              Click any skill badge to cycle Found → Unverified → Missing
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="inline-flex items-center rounded-full border border-[#BFDBFE] bg-[#EFF6FF] px-3 py-1 text-[11px] font-semibold uppercase tracking-wide text-[#1D4ED8]">
            Sample Data
          </span>
          <button
            type="button"
            onClick={handleReset}
            className="inline-flex items-center gap-1 rounded-lg border border-[#DCE3EC] px-2.5 py-1 text-xs font-medium text-[#475569] hover:border-[#1D63ED] hover:text-[#1D63ED] cursor-pointer"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Reset
          </button>
        </div>
      </div>

      <div className="mt-5 grid gap-6 lg:grid-cols-2">
        {/* Required group */}
        <div>
          <div className="mb-3 flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-[#0B1628]">
              Required Skills (80% weight)
            </span>
            <label className="inline-flex items-center gap-1.5 text-xs text-[#64748B] cursor-pointer">
              <input
                type="checkbox"
                checked={includeRequired}
                onChange={(e) => setIncludeRequired(e.target.checked)}
                className="accent-[#1D63ED]"
              />
              Include group
            </label>
          </div>
          <div className="space-y-2">
            {skills
              .filter((s) => s.group === 'required')
              .map((skill) => (
                <div
                  key={skill.id}
                  className={`flex items-center justify-between rounded-xl border border-[#E5EBF2] px-3.5 py-2.5 ${
                    includeRequired ? 'bg-white' : 'bg-[#F8FAFC] opacity-50'
                  }`}
                >
                  <span className="text-sm font-medium text-[#0B1628]">
                    {skill.name}
                  </span>
                  <button
                    type="button"
                    disabled={!includeRequired}
                    onClick={() => handleCycle(skill.id)}
                    className={`rounded-lg border px-2.5 py-1 text-xs font-semibold transition cursor-pointer disabled:cursor-not-allowed ${STATUS_STYLES[skill.status]}`}
                  >
                    {skill.status} ({STATUS_VALUES[skill.status]})
                  </button>
                </div>
              ))}
          </div>
        </div>

        {/* Preferred group */}
        <div>
          <div className="mb-3 flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-[#0B1628]">
              Preferred Skills (20% weight)
            </span>
            <label className="inline-flex items-center gap-1.5 text-xs text-[#64748B] cursor-pointer">
              <input
                type="checkbox"
                checked={includePreferred}
                onChange={(e) => setIncludePreferred(e.target.checked)}
                className="accent-[#1D63ED]"
              />
              Include group
            </label>
          </div>
          <div className="space-y-2">
            {skills
              .filter((s) => s.group === 'preferred')
              .map((skill) => (
                <div
                  key={skill.id}
                  className={`flex items-center justify-between rounded-xl border border-[#E5EBF2] px-3.5 py-2.5 ${
                    includePreferred ? 'bg-white' : 'bg-[#F8FAFC] opacity-50'
                  }`}
                >
                  <span className="text-sm font-medium text-[#0B1628]">
                    {skill.name}
                  </span>
                  <button
                    type="button"
                    disabled={!includePreferred}
                    onClick={() => handleCycle(skill.id)}
                    className={`rounded-lg border px-2.5 py-1 text-xs font-semibold transition cursor-pointer disabled:cursor-not-allowed ${STATUS_STYLES[skill.status]}`}
                  >
                    {skill.status} ({STATUS_VALUES[skill.status]})
                  </button>
                </div>
              ))}
          </div>
        </div>
      </div>

      {/* Live calculation breakdown */}
      <div className="mt-6 rounded-xl bg-[#0B1628] p-5 text-white">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-[#94A3B8]">
              Transparent Calculation
            </p>
            <p className="mt-1 font-mono text-sm text-[#E2E8F0]">{formulaNote}</p>
            <p className="mt-1.5 text-xs text-[#94A3B8]">
              Required avg:{' '}
              {reqAvg !== null ? `${(reqAvg * 100).toFixed(1)}%` : 'empty'} •
              Preferred avg:{' '}
              {prefAvg !== null ? `${(prefAvg * 100).toFixed(1)}%` : 'empty'}
            </p>
          </div>

          <div className="shrink-0 text-left sm:text-right">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-[#22D3EE]">
              Skill Match Score
            </p>
            <p className="mt-0.5 text-3xl font-extrabold font-[var(--font-display)] tabular-nums">
              {finalScore !== null ? `${finalScore.toFixed(1)}%` : 'No score'}
            </p>
          </div>
        </div>

        <div className="mt-4 flex items-start gap-2 border-t border-white/10 pt-3 text-xs text-[#CBD5E1]">
          <Info className="mt-0.5 h-4 w-4 shrink-0 text-[#22D3EE]" />
          <span>
            Illustrative sample data only. This score measures skill coverage against a
            job description — it is <strong>never</strong> a probability of being hired.
          </span>
        </div>
      </div>
    </div>
  );
}
