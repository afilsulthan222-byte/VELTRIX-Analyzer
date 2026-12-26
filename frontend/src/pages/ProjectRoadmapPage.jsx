import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Circle,
  Layers,
  Lock,
  Unlock,
} from 'lucide-react';
import { api, extractErrorMessage } from '../services/api';

const FILTERS = ['All Phases', 'Completed', 'In Progress', 'Planned', 'Blocked'];

const STATUS_BADGE = {
  DONE: 'bg-[#ECFEFF] text-[#0E7490] border-[#A5F3FC]',
  'IN PROGRESS': 'bg-[#EFF6FF] text-[#1D4ED8] border-[#BFDBFE]',
  NEXT: 'bg-[#1D63ED] text-white border-[#1D63ED]',
  PLANNED: 'bg-[#F8FAFC] text-[#475569] border-[#CBD5E1]',
  BLOCKED: 'bg-[#FEF2F2] text-[#991B1B] border-[#FECACA]',
};

export function ProjectRoadmapPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [data, setData] = useState(null);
  const [filter, setFilter] = useState('All Phases');
  const [selectedPhaseNum, setSelectedPhaseNum] = useState(
    Number(searchParams.get('phase')) || 1
  );
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  async function loadRoadmap(activeFilter = filter) {
    setError('');
    try {
      const params =
        activeFilter === 'All Phases' ? {} : { status: activeFilter.toUpperCase() };
      const res = await api.get('/project-roadmap', { params });
      setData(res.data);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadRoadmap(filter);
  }, [filter]);

  useEffect(() => {
    const qPhase = Number(searchParams.get('phase'));
    if (qPhase >= 1 && qPhase <= 12) setSelectedPhaseNum(qPhase);
  }, [searchParams]);

  function selectPhase(num) {
    setSelectedPhaseNum(num);
    setSearchParams({ phase: String(num) });
  }

  async function handleToggleTask(taskId, isCompleted) {
    setError('');
    try {
      await api.put(`/project-roadmap/tasks/${taskId}`, { is_completed: isCompleted });
      await loadRoadmap(filter);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  async function handleToggleBlock(phaseNumber, isBlocked) {
    setError('');
    try {
      await api.put(`/project-roadmap/${phaseNumber}/blocked`, { is_blocked: isBlocked });
      await loadRoadmap(filter);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  const phases = data?.phases || [];
  const activePhase =
    phases.find((p) => p.phase_number === selectedPhaseNum) || phases[0] || null;

  return (
    <section className="bg-[#F4F6F9] py-10 min-h-[calc(100vh-140px)]">
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8 space-y-6">
        {/* Header + Overall Real Progress */}
        <div className="card-surface rounded-2xl p-6 sm:p-8">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <div className="inline-flex items-center gap-1.5 rounded-full bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D63ED]">
                <Layers className="h-3.5 w-3.5" />
                Database-Persisted • Interactive
              </div>
              <h1 className="mt-3 text-3xl font-extrabold tracking-tight text-[#0B1628]">
                12-Phase Project Roadmap
              </h1>
              <p className="mt-1 text-sm text-[#475569]">
                Click any phase to inspect objectives, technologies, dependencies, deliverables, and toggle real tasks saved in SQLite.
              </p>
            </div>
            <div className="text-left sm:text-right">
              <p className="text-xs font-semibold uppercase tracking-wider text-[#64748B]">
                Overall Progress
              </p>
              <p className="text-3xl font-extrabold text-[#0B1628] tabular-nums">
                {data?.overall_progress_pct ?? 0}%
              </p>
              <p className="text-xs text-[#64748B]">
                {data?.completed_tasks ?? 0} / {data?.total_tasks ?? 0} tasks completed
              </p>
            </div>
          </div>

          <div className="mt-5 h-2.5 w-full overflow-hidden rounded-full bg-[#E2E8F0]">
            <div
              className="h-full rounded-full bg-gradient-to-r from-[#1D63ED] to-[#06B6D4] transition-all duration-300"
              style={{ width: `${data?.overall_progress_pct ?? 0}%` }}
            />
          </div>

          {/* Filter pills */}
          <div className="mt-5 flex flex-wrap gap-2">
            {FILTERS.map((f) => (
              <button
                key={f}
                type="button"
                onClick={() => setFilter(f)}
                className={`rounded-full border px-3.5 py-1.5 text-xs font-semibold transition cursor-pointer ${
                  filter === f
                    ? 'border-[#1D63ED] bg-[#1D63ED] text-white'
                    : 'border-[#DCE3EC] bg-white text-[#475569] hover:border-[#1D63ED]'
                }`}
              >
                {f}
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
          <div className="py-12 text-center text-sm text-[#64748B]">Loading 12-phase roadmap…</div>
        ) : (
          <div className="grid gap-6 lg:grid-cols-12">
            {/* Phase list */}
            <div className="space-y-2.5 lg:col-span-5">
              {phases.length === 0 ? (
                <div className="card-surface rounded-2xl p-6 text-sm text-[#64748B]">
                  No phases match the selected filter ({filter}).
                </div>
              ) : (
                phases.map((p) => {
                  const selected = activePhase?.phase_number === p.phase_number;
                  return (
                    <button
                      key={p.id}
                      type="button"
                      onClick={() => selectPhase(p.phase_number)}
                      className={`w-full text-left rounded-2xl border p-4 transition cursor-pointer ${
                        selected
                          ? 'border-[#1D63ED] bg-white shadow-md ring-1 ring-[#1D63ED]/25'
                          : 'border-[#DCE3EC] bg-white hover:border-[#93C5FD]'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <div className="flex items-center gap-3 min-w-0">
                          <span
                            className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-lg text-xs font-bold ${
                              p.status === 'DONE'
                                ? 'bg-[#0891B2] text-white'
                                : p.status === 'IN PROGRESS'
                                ? 'bg-[#1D63ED] text-white'
                                : p.status === 'BLOCKED'
                                ? 'bg-[#DC2626] text-white'
                                : 'bg-[#E2E8F0] text-[#475569]'
                            }`}
                          >
                            {p.phase_number}
                          </span>
                          <span className="truncate text-sm font-bold text-[#0B1628]">
                            {p.title}
                          </span>
                        </div>
                        <span
                          className={`shrink-0 rounded-full border px-2 py-0.5 text-[10px] font-semibold uppercase ${
                            STATUS_BADGE[p.status] || STATUS_BADGE.PLANNED
                          }`}
                        >
                          {p.status}
                        </span>
                      </div>
                      <div className="mt-3 flex items-center gap-2">
                        <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-[#E2E8F0]">
                          <div
                            className="h-full rounded-full bg-[#0891B2] transition-all"
                            style={{ width: `${p.progress_pct}%` }}
                          />
                        </div>
                        <span className="text-[11px] font-semibold text-[#64748B] tabular-nums">
                          {p.progress_pct}% ({p.completed_tasks}/{p.total_tasks})
                        </span>
                      </div>
                    </button>
                  );
                })
              )}
            </div>

            {/* Detail panel */}
            <div className="lg:col-span-7">
              {activePhase ? (
                <div className="card-surface rounded-2xl p-6 sm:p-8 space-y-6 lg:sticky lg:top-20">
                  <div className="flex flex-wrap items-start justify-between gap-3 border-b border-[#E5EBF2] pb-4">
                    <div>
                      <p className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">
                        Phase {activePhase.phase_number} of 12
                      </p>
                      <h2 className="mt-1 text-2xl font-extrabold text-[#0B1628]">
                        {activePhase.title}
                      </h2>
                      <p className="mt-2 text-sm leading-relaxed text-[#475569]">
                        {activePhase.description}
                      </p>
                    </div>
                    <div className="flex flex-col items-end gap-2">
                      <span
                        className={`rounded-full border px-3 py-1 text-xs font-semibold uppercase ${
                          STATUS_BADGE[activePhase.status] || STATUS_BADGE.PLANNED
                        }`}
                      >
                        {activePhase.status}
                      </span>
                      <button
                        type="button"
                        onClick={() =>
                          handleToggleBlock(activePhase.phase_number, !activePhase.is_blocked)
                        }
                        className="inline-flex items-center gap-1 rounded-lg border border-[#DCE3EC] px-2.5 py-1 text-[11px] font-medium text-[#475569] hover:border-[#DC2626] hover:text-[#DC2626] cursor-pointer"
                      >
                        {activePhase.is_blocked ? (
                          <>
                            <Unlock className="h-3 w-3" /> Unblock Phase
                          </>
                        ) : (
                          <>
                            <Lock className="h-3 w-3" /> Mark Blocked
                          </>
                        )}
                      </button>
                    </div>
                  </div>

                  {/* Interactive Tasks */}
                  <div>
                    <div className="flex items-center justify-between mb-2.5">
                      <h3 className="text-xs font-bold uppercase tracking-wider text-[#64748B]">
                        Tasks ({activePhase.completed_tasks}/{activePhase.total_tasks})
                      </h3>
                      <span className="text-xs font-bold text-[#0891B2] tabular-nums">
                        {activePhase.progress_pct}% complete
                      </span>
                    </div>
                    <div className="space-y-2">
                      {activePhase.tasks.map((task) => (
                        <label
                          key={task.id}
                          className={`flex items-start gap-3 rounded-xl border p-3 transition cursor-pointer ${
                            task.is_completed
                              ? 'border-[#A5F3FC] bg-[#ECFEFF]/50'
                              : 'border-[#E5EBF2] bg-white hover:border-[#93C5FD]'
                          }`}
                        >
                          <input
                            type="checkbox"
                            checked={task.is_completed}
                            onChange={() => handleToggleTask(task.id, !task.is_completed)}
                            className="sr-only"
                          />
                          {task.is_completed ? (
                            <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-[#0891B2]" />
                          ) : (
                            <Circle className="mt-0.5 h-5 w-5 shrink-0 text-[#94A3B8]" />
                          )}
                          <span
                            className={`text-sm ${
                              task.is_completed ? 'text-[#0E7490] line-through' : 'text-[#0B1628]'
                            }`}
                          >
                            {task.title}
                          </span>
                        </label>
                      ))}
                    </div>
                  </div>

                  {/* Metadata Grid */}
                  <div className="grid gap-4 sm:grid-cols-2">
                    <div className="rounded-xl bg-[#F8FAFC] p-4">
                      <h3 className="text-[11px] font-bold uppercase tracking-wider text-[#64748B]">
                        Objectives
                      </h3>
                      <ul className="mt-2 list-disc pl-4 space-y-1 text-xs text-[#334155]">
                        {activePhase.objectives.map((o) => (
                          <li key={o}>{o}</li>
                        ))}
                      </ul>
                    </div>

                    <div className="rounded-xl bg-[#F8FAFC] p-4">
                      <h3 className="text-[11px] font-bold uppercase tracking-wider text-[#64748B]">
                        Expected Deliverables
                      </h3>
                      <ul className="mt-2 list-disc pl-4 space-y-1 text-xs text-[#334155]">
                        {activePhase.deliverables.map((d) => (
                          <li key={d}>{d}</li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  <div className="grid gap-4 sm:grid-cols-2">
                    <div>
                      <h3 className="text-[11px] font-bold uppercase tracking-wider text-[#64748B]">
                        Technologies Used
                      </h3>
                      <div className="mt-2 flex flex-wrap gap-1.5">
                        {activePhase.technologies.map((t) => (
                          <span
                            key={t}
                            className="rounded-lg border border-[#BFDBFE] bg-[#EFF6FF] px-2.5 py-1 text-[11px] font-semibold text-[#1D4ED8]"
                          >
                            {t}
                          </span>
                        ))}
                      </div>
                    </div>
                    <div>
                      <h3 className="text-[11px] font-bold uppercase tracking-wider text-[#64748B]">
                        Dependencies
                      </h3>
                      <p className="mt-2 text-xs text-[#334155]">
                        {activePhase.dependencies.join(', ')}
                      </p>
                    </div>
                  </div>

                  {/* Prev / Next Navigation */}
                  <div className="flex items-center justify-between border-t border-[#E5EBF2] pt-4">
                    <button
                      type="button"
                      disabled={!activePhase.previous_phase}
                      onClick={() => selectPhase(activePhase.previous_phase)}
                      className="inline-flex items-center gap-1.5 rounded-xl border border-[#DCE3EC] px-3.5 py-2 text-xs font-semibold text-[#0B1628] hover:border-[#1D63ED] disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
                    >
                      <ArrowLeft className="h-3.5 w-3.5" />
                      {activePhase.previous_phase
                        ? `Phase ${activePhase.previous_phase}`
                        : 'Start'}
                    </button>
                    <button
                      type="button"
                      disabled={!activePhase.next_phase}
                      onClick={() => selectPhase(activePhase.next_phase)}
                      className="inline-flex items-center gap-1.5 rounded-xl bg-[#1D63ED] px-3.5 py-2 text-xs font-semibold text-white hover:bg-[#1752C9] disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
                    >
                      {activePhase.next_phase ? `Phase ${activePhase.next_phase}` : 'Final Phase'}
                      <ArrowRight className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>
              ) : null}
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
