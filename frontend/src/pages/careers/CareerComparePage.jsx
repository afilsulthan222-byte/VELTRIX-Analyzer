import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, GitCompareArrows } from 'lucide-react';
import { api } from '../../services/api';

export function CareerComparePage() {
  const [careers, setCareers] = useState([]);
  const [slugA, setSlugA] = useState('data-scientist');
  const [slugB, setSlugB] = useState('ai-engineer');
  const [detailA, setDetailA] = useState(null);
  const [detailB, setDetailB] = useState(null);

  useEffect(() => {
    api.get('/careers').then(({ data }) => setCareers(data.items || [])).catch(() => {});
  }, []);

  useEffect(() => {
    if (slugA) api.get(`/careers/${slugA}/roadmap`).then(({ data }) => setDetailA(data)).catch(() => {});
  }, [slugA]);

  useEffect(() => {
    if (slugB) api.get(`/careers/${slugB}/roadmap`).then(({ data }) => setDetailB(data)).catch(() => {});
  }, [slugB]);

  const skillsA = new Set((detailA?.career?.required_skills || []).map((s) => s.toLowerCase()));
  const shared = (detailB?.career?.required_skills || []).filter((s) => skillsA.has(s.toLowerCase()));

  return (
    <section className="bg-[#F4F6F9] py-10 min-h-[calc(100vh-140px)]">
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8 space-y-6">
        <Link to="/careers" className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#1D63ED] hover:underline">
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Explore Careers
        </Link>

        <div className="card-surface rounded-2xl p-6">
          <h1 className="flex items-center gap-2 text-2xl font-extrabold text-[#0B1628]">
            <GitCompareArrows className="h-6 w-6 text-[#1D63ED]" />
            Compare Two Careers Side by Side
          </h1>
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            <select value={slugA} onChange={(e) => setSlugA(e.target.value)} className="rounded-xl border border-[#DCE3EC] bg-white px-3.5 py-2.5 text-sm font-semibold">
              {careers.map((c) => <option key={c.slug} value={c.slug}>{c.title}</option>)}
            </select>
            <select value={slugB} onChange={(e) => setSlugB(e.target.value)} className="rounded-xl border border-[#DCE3EC] bg-white px-3.5 py-2.5 text-sm font-semibold">
              {careers.map((c) => <option key={c.slug} value={c.slug}>{c.title}</option>)}
            </select>
          </div>

          {shared.length > 0 && (
            <div className="mt-4 rounded-xl bg-[#ECFEFF] border border-[#A5F3FC] p-3 text-xs text-[#0E7490]">
              <strong>Shared Core Skills ({shared.length}):</strong> {shared.join(', ')}
            </div>
          )}
        </div>

        {detailA && detailB && (
          <div className="grid gap-6 md:grid-cols-2">
            {[detailA, detailB].map((d) => (
              <div key={d.career.id} className="card-surface rounded-2xl p-6 space-y-4">
                <div>
                  <span className="text-xs font-bold uppercase text-[#0891B2]">{d.career.category} • {d.career.difficulty}</span>
                  <h2 className="mt-1 text-xl font-extrabold text-[#0B1628]">{d.career.title}</h2>
                  <p className="mt-1 text-xs text-[#475569]">{d.career.description}</p>
                </div>

                <div>
                  <h3 className="text-xs font-bold uppercase text-[#64748B]">Required Skills</h3>
                  <div className="mt-2 flex flex-wrap gap-1.5">
                    {d.career.required_skills.map((s) => (
                      <span key={s} className="rounded-md bg-[#EFF6FF] px-2 py-0.5 text-xs font-medium text-[#1D4ED8]">{s}</span>
                    ))}
                  </div>
                </div>

                <div>
                  <h3 className="text-xs font-bold uppercase text-[#64748B]">Languages & Tools</h3>
                  <p className="mt-1 text-xs text-[#334155]">
                    {d.career.programming_languages.join(', ')} • {d.career.tools_technologies.slice(0, 6).join(', ')}
                  </p>
                </div>

                <div className="rounded-xl bg-[#F8FAFC] p-3.5 text-xs text-[#334155] space-y-1">
                  <p><strong>Month 1:</strong> {d.months[0]?.title}</p>
                  <p><strong>Month 6:</strong> {d.months[5]?.title}</p>
                  <p><strong>Month 12:</strong> {d.months[11]?.title}</p>
                </div>

                <Link
                  to={`/careers/${d.career.slug}/roadmap`}
                  className="inline-block rounded-xl bg-[#1D63ED] px-4 py-2 text-xs font-semibold text-white hover:bg-[#1752C9]"
                >
                  Open {d.career.title} Roadmap →
                </Link>
              </div>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
