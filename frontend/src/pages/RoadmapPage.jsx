import { useEffect, useState } from 'react';
import { BookOpen, CheckCircle2, Circle, ExternalLink } from 'lucide-react';
import { api, extractErrorMessage } from '../services/api';

export function RoadmapPage() {
  const [roadmaps, setRoadmaps] = useState([]);
  const [resources, setResources] = useState([]);
  const [note, setNote] = useState('');
  const [topicFilter, setTopicFilter] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/roadmap').then(({ data }) => setRoadmaps(data || [])).catch(() => {});
    api.get('/resources').then(({ data }) => {
      setResources(data.items || []);
      setNote(data.note || '');
    }).catch(() => {});
  }, []);

  async function toggleItem(roadmapId, itemId, completed) {
    setError('');
    try {
      const { data } = await api.put('/roadmap/toggle', {
        roadmap_id: roadmapId,
        item_id: itemId,
        completed,
      });
      setRoadmaps((prev) =>
        prev.map((r) => (r.id === roadmapId ? { ...r, items: data.items } : r))
      );
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  const filteredResources = topicFilter.trim()
    ? resources.filter((r) =>
        r.topic.toLowerCase().includes(topicFilter.trim().toLowerCase()) ||
        r.title.toLowerCase().includes(topicFilter.trim().toLowerCase())
      )
    : resources;

  return (
    <div className="space-y-8">
      <div>
        <p className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">Learning Roadmap</p>
        <h1 className="mt-1 text-2xl font-extrabold text-[#0B1628]">Structured Study Plan & Curated Resources</h1>
        <p className="mt-1 text-sm text-[#475569]">
          Connected directly to your identified skill gaps with weekly goals, projects, and completion tracking.
        </p>
      </div>

      {error && (
        <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3 text-xs text-[#991B1B]">
          {error}
        </div>
      )}

      {roadmaps.length > 0 ? (
        roadmaps.map((rm) => (
          <div key={rm.id} className="card-surface rounded-2xl p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#E5EBF2] pb-3">
              <div>
                <h2 className="text-lg font-bold text-[#0B1628]">{rm.title}</h2>
                <p className="text-xs text-[#64748B]">
                  Review: {rm.review_status} • Mode: {rm.ai_mode}
                </p>
              </div>
              <span className="rounded-full bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D4ED8]">
                {(rm.items || []).filter((i) => i.completed).length} / {(rm.items || []).length} complete
              </span>
            </div>

            <div className="space-y-3">
              {(rm.items || []).map((item) => (
                <div
                  key={item.id}
                  className={`rounded-xl border p-4 transition ${
                    item.completed ? 'border-[#A5F3FC] bg-[#ECFEFF]/50' : 'border-[#E5EBF2] bg-white'
                  }`}
                >
                  <div className="flex items-start gap-3">
                    <button
                      type="button"
                      onClick={() => toggleItem(rm.id, item.id, !item.completed)}
                      className="mt-0.5 shrink-0 cursor-pointer"
                      aria-label={`Mark week ${item.week} ${item.completed ? 'incomplete' : 'complete'}`}
                    >
                      {item.completed ? (
                        <CheckCircle2 className="h-5 w-5 text-[#0891B2]" />
                      ) : (
                        <Circle className="h-5 w-5 text-[#94A3B8]" />
                      )}
                    </button>
                    <div className="flex-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs font-bold uppercase text-[#1D63ED]">Week {item.week}</span>
                        <h3 className="text-sm font-bold text-[#0B1628]">{item.skill_name}</h3>
                        <span className="rounded-full bg-[#F1F5F9] px-2 py-0.5 text-[10px] font-semibold text-[#475569]">
                          {item.level} • {item.estimated_time}
                        </span>
                      </div>
                      <p className="mt-1 text-xs text-[#334155]">{item.goal}</p>
                      <p className="mt-1 text-xs text-[#64748B]">
                        <strong>Project:</strong> {item.practical_project}
                      </p>
                      <p className="mt-0.5 text-xs text-[#64748B]">
                        <strong>Milestone:</strong> {item.assessment_milestone}
                      </p>
                      {item.resources?.length > 0 && (
                        <div className="mt-2.5 flex flex-wrap gap-2">
                          {item.resources.map((res) => (
                            <a
                              key={res.id}
                              href={res.url}
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-center gap-1 rounded-lg border border-[#DCE3EC] bg-[#F8FAFC] px-2.5 py-1 text-xs font-medium text-[#1D63ED] hover:border-[#1D63ED]"
                            >
                              {res.title}
                              <ExternalLink className="h-3 w-3" />
                            </a>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))
      ) : (
        <div className="card-surface rounded-2xl p-6 text-sm text-[#475569]">
          No personalised roadmap generated yet. Run a <strong>Skill Gap Analysis</strong> to build one automatically.
        </div>
      )}

      {/* Curated Demo Resource Catalogue */}
      <div className="space-y-4">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h2 className="flex items-center gap-2 text-lg font-bold text-[#0B1628]">
              <BookOpen className="h-5 w-5 text-[#1D63ED]" />
              Curated Learning Catalogue
            </h2>
            {note && <p className="mt-1 text-xs text-[#64748B]">{note}</p>}
          </div>
          <input
            value={topicFilter}
            onChange={(e) => setTopicFilter(e.target.value)}
            placeholder="Filter by topic (e.g. Python, SQL)…"
            className="rounded-xl border border-[#DCE3EC] bg-white px-3.5 py-2 text-xs"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {filteredResources.map((r) => (
            <div key={r.id} className="card-surface flex flex-col rounded-2xl p-5">
              <div className="flex items-center justify-between gap-2">
                <span className="rounded-full bg-[#EFF6FF] px-2.5 py-0.5 text-[10px] font-semibold text-[#1D4ED8]">
                  {r.topic}
                </span>
                <span
                  className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                    r.url_verified
                      ? 'bg-[#ECFEFF] text-[#0E7490]'
                      : 'bg-[#FEF3C7] text-[#92400E]'
                  }`}
                >
                  {r.url_verified ? 'Verified Link' : 'Search Query'}
                </span>
              </div>
              <h3 className="mt-3 text-sm font-bold text-[#0B1628]">{r.title}</h3>
              <p className="mt-0.5 text-xs text-[#64748B]">
                {r.provider} • {r.difficulty} • {r.resource_type}
              </p>
              <p className="mt-2 flex-1 text-xs leading-relaxed text-[#475569]">
                {r.recommendation_reason}
              </p>
              <a
                href={r.url}
                target="_blank"
                rel="noreferrer"
                className="mt-4 inline-flex items-center gap-1 text-xs font-semibold text-[#1D63ED] hover:underline"
              >
                Open resource
                <ExternalLink className="h-3.5 w-3.5" />
              </a>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
