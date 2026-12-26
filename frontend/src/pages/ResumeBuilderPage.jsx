import { useEffect, useState } from 'react';
import { Plus, Printer, Save, Trash2 } from 'lucide-react';
import { api, extractErrorMessage } from '../services/api';

const EMPTY_FORM = {
  id: null,
  title: 'My Software Resume',
  summary: '',
  personal_info: { full_name: '', email: '', phone: '', location: '', github: '', linkedin: '' },
  technical_skills_text: '',
  soft_skills_text: '',
  achievements_text: '',
  education: [{ institution: '', degree: '', field_of_study: '', start_year: '', end_year: '', grade: '' }],
  projects: [{ title: '', description: '', tech_stack: '', link: '' }],
  experience: [{ role: '', company: '', duration: '', description: '' }],
  certifications: [{ name: '', issuer: '', year: '' }],
};

export function ResumeBuilderPage() {
  const [form, setForm] = useState(EMPTY_FORM);
  const [savedResumes, setSavedResumes] = useState([]);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .get('/resumes')
      .then(({ data }) => {
        setSavedResumes(data);
        if (data.length > 0) loadResumeIntoForm(data[0]);
      })
      .catch(() => {});
  }, []);

  function loadResumeIntoForm(r) {
    setForm({
      id: r.id,
      title: r.title || 'My Resume',
      summary: r.summary || '',
      personal_info: {
        full_name: r.personal_info?.full_name || '',
        email: r.personal_info?.email || '',
        phone: r.personal_info?.phone || '',
        location: r.personal_info?.location || '',
        github: r.personal_info?.github || '',
        linkedin: r.personal_info?.linkedin || '',
      },
      technical_skills_text: (r.technical_skills || []).join(', '),
      soft_skills_text: (r.soft_skills || []).join(', '),
      achievements_text: (r.achievements || []).join('\n'),
      education: r.education?.length ? r.education : EMPTY_FORM.education,
      projects: r.projects?.length ? r.projects : EMPTY_FORM.projects,
      experience: r.experience?.length ? r.experience : EMPTY_FORM.experience,
      certifications: r.certifications?.length ? r.certifications : EMPTY_FORM.certifications,
    });
  }

  function updateListItem(key, idx, field, value) {
    setForm((prev) => ({
      ...prev,
      [key]: prev[key].map((item, i) => (i === idx ? { ...item, [field]: value } : item)),
    }));
  }

  function addListItem(key, template) {
    setForm((prev) => ({ ...prev, [key]: [...prev[key], template] }));
  }

  function removeListItem(key, idx) {
    setForm((prev) => ({ ...prev, [key]: prev[key].filter((_, i) => i !== idx) }));
  }

  async function handleSave(e) {
    e.preventDefault();
    setSaving(true);
    setMessage('');
    setError('');
    try {
      const payload = {
        id: form.id,
        title: form.title,
        summary: form.summary,
        personal_info: form.personal_info,
        technical_skills: form.technical_skills_text
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean),
        soft_skills: form.soft_skills_text
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean),
        achievements: form.achievements_text
          .split('\n')
          .map((s) => s.trim())
          .filter(Boolean),
        education: form.education.filter((x) => x.institution || x.degree),
        projects: form.projects.filter((x) => x.title || x.description),
        experience: form.experience.filter((x) => x.role || x.company),
        certifications: form.certifications.filter((x) => x.name),
      };
      const { data } = await api.post('/resumes/build', payload);
      setForm((prev) => ({ ...prev, id: data.id }));
      setSavedResumes((prev) => [data, ...prev.filter((r) => r.id !== data.id)]);
      setMessage(`Saved "${data.title}" (${data.completion_pct}% complete).`);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  const techList = form.technical_skills_text
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4 print:hidden">
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">Resume Builder</p>
          <h1 className="mt-1 text-2xl font-extrabold text-[#0B1628]">Build & Preview Your Resume</h1>
          <p className="mt-1 text-sm text-[#475569]">
            Review and edit every section before downloading as PDF.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => setForm(EMPTY_FORM)}
            className="rounded-xl border border-[#DCE3EC] bg-white px-3.5 py-2 text-xs font-semibold text-[#334155] hover:border-[#1D63ED] cursor-pointer"
          >
            New Draft
          </button>
          <button
            type="button"
            onClick={() => window.print()}
            className="inline-flex items-center gap-1.5 rounded-xl bg-[#0B1628] px-4 py-2 text-xs font-semibold text-white hover:bg-[#12233D] cursor-pointer"
          >
            <Printer className="h-4 w-4" />
            Download PDF
          </button>
        </div>
      </div>

      {savedResumes.length > 0 && (
        <div className="flex flex-wrap gap-2 print:hidden">
          {savedResumes.map((r) => (
            <button
              key={r.id}
              type="button"
              onClick={() => loadResumeIntoForm(r)}
              className={`rounded-full border px-3 py-1 text-xs font-semibold cursor-pointer ${
                form.id === r.id
                  ? 'border-[#1D63ED] bg-[#EFF6FF] text-[#1D63ED]'
                  : 'border-[#DCE3EC] bg-white text-[#475569]'
              }`}
            >
              {r.title} ({r.completion_pct}%)
            </button>
          ))}
        </div>
      )}

      {message && (
        <div className="rounded-xl border border-[#A5F3FC] bg-[#ECFEFF] p-3 text-sm text-[#0E7490] print:hidden">
          {message}
        </div>
      )}
      {error && (
        <div className="rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3 text-sm text-[#991B1B] print:hidden">
          {error}
        </div>
      )}

      <div className="grid gap-6 xl:grid-cols-12">
        {/* Editor form */}
        <form onSubmit={handleSave} className="space-y-5 xl:col-span-7 print:hidden">
          <div className="card-surface rounded-2xl p-5 space-y-3">
            <h2 className="text-sm font-bold text-[#0B1628]">Personal Details</h2>
            <input
              value={form.title}
              onChange={(e) => setForm({ ...form, title: e.target.value })}
              placeholder="Resume title"
              className="w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
            />
            <div className="grid gap-3 sm:grid-cols-2">
              {['full_name', 'email', 'phone', 'location', 'github', 'linkedin'].map((field) => (
                <input
                  key={field}
                  value={form.personal_info[field] || ''}
                  onChange={(e) =>
                    setForm({ ...form, personal_info: { ...form.personal_info, [field]: e.target.value } })
                  }
                  placeholder={field.replace('_', ' ').replace(/\b\w/g, (c) => c.toUpperCase())}
                  className="rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
                />
              ))}
            </div>
            <textarea
              rows={3}
              value={form.summary}
              onChange={(e) => setForm({ ...form, summary: e.target.value })}
              placeholder="Editable professional summary…"
              className="w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
            />
          </div>

          <div className="card-surface rounded-2xl p-5 space-y-3">
            <h2 className="text-sm font-bold text-[#0B1628]">Skills & Achievements</h2>
            <input
              value={form.technical_skills_text}
              onChange={(e) => setForm({ ...form, technical_skills_text: e.target.value })}
              placeholder="Technical skills (comma-separated, e.g. Python, React, SQL, FastAPI, Git)"
              className="w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
            />
            <input
              value={form.soft_skills_text}
              onChange={(e) => setForm({ ...form, soft_skills_text: e.target.value })}
              placeholder="Soft skills (comma-separated, e.g. Communication, Teamwork)"
              className="w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
            />
            <textarea
              rows={2}
              value={form.achievements_text}
              onChange={(e) => setForm({ ...form, achievements_text: e.target.value })}
              placeholder="Achievements (one per line)"
              className="w-full rounded-xl border border-[#DCE3EC] px-3 py-2 text-sm"
            />
          </div>

          <div className="card-surface rounded-2xl p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold text-[#0B1628]">Education</h2>
              <button
                type="button"
                onClick={() =>
                  addListItem('education', { institution: '', degree: '', field_of_study: '', start_year: '', end_year: '', grade: '' })
                }
                className="inline-flex items-center gap-1 text-xs font-semibold text-[#1D63ED] cursor-pointer"
              >
                <Plus className="h-3.5 w-3.5" /> Add
              </button>
            </div>
            {form.education.map((ed, i) => (
              <div key={i} className="grid gap-2 rounded-xl border border-[#E5EBF2] p-3 sm:grid-cols-2">
                <input
                  value={ed.institution}
                  onChange={(e) => updateListItem('education', i, 'institution', e.target.value)}
                  placeholder="Institution"
                  className="rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                />
                <input
                  value={ed.degree}
                  onChange={(e) => updateListItem('education', i, 'degree', e.target.value)}
                  placeholder="Degree (e.g. B.Tech CSE AI & DS)"
                  className="rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                />
                <input
                  value={ed.end_year}
                  onChange={(e) => updateListItem('education', i, 'end_year', e.target.value)}
                  placeholder="Graduation Year"
                  className="rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                />
                <div className="flex gap-2">
                  <input
                    value={ed.grade}
                    onChange={(e) => updateListItem('education', i, 'grade', e.target.value)}
                    placeholder="CGPA / Grade"
                    className="min-w-0 flex-1 rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                  />
                  {form.education.length > 1 && (
                    <button type="button" onClick={() => removeListItem('education', i)} className="text-[#94A3B8] hover:text-[#DC2626] cursor-pointer">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>

          <div className="card-surface rounded-2xl p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold text-[#0B1628]">Projects (Add Evidence!)</h2>
              <button
                type="button"
                onClick={() => addListItem('projects', { title: '', description: '', tech_stack: '', link: '' })}
                className="inline-flex items-center gap-1 text-xs font-semibold text-[#1D63ED] cursor-pointer"
              >
                <Plus className="h-3.5 w-3.5" /> Add
              </button>
            </div>
            {form.projects.map((p, i) => (
              <div key={i} className="space-y-2 rounded-xl border border-[#E5EBF2] p-3">
                <div className="flex gap-2">
                  <input
                    value={p.title}
                    onChange={(e) => updateListItem('projects', i, 'title', e.target.value)}
                    placeholder="Project title"
                    className="flex-1 rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                  />
                  <input
                    value={p.tech_stack}
                    onChange={(e) => updateListItem('projects', i, 'tech_stack', e.target.value)}
                    placeholder="Tech stack (e.g. Python, FastAPI, React)"
                    className="flex-1 rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                  />
                  {form.projects.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeListItem('projects', i)}
                      aria-label="Remove project"
                      className="text-[#94A3B8] hover:text-[#DC2626] cursor-pointer"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  )}
                </div>
                <textarea
                  rows={2}
                  value={p.description}
                  onChange={(e) => updateListItem('projects', i, 'description', e.target.value)}
                  placeholder="Describe what you built and which skills you used…"
                  className="w-full rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                />
              </div>
            ))}
          </div>

          <div className="card-surface rounded-2xl p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold text-[#0B1628]">Internships & Experience</h2>
              <button
                type="button"
                onClick={() => addListItem('experience', { role: '', company: '', duration: '', description: '' })}
                className="inline-flex items-center gap-1 text-xs font-semibold text-[#1D63ED] cursor-pointer"
              >
                <Plus className="h-3.5 w-3.5" /> Add
              </button>
            </div>
            {form.experience.map((ex, i) => (
              <div key={i} className="space-y-2 rounded-xl border border-[#E5EBF2] p-3">
                <div className="grid gap-2 sm:grid-cols-3">
                  <input
                    value={ex.role}
                    onChange={(e) => updateListItem('experience', i, 'role', e.target.value)}
                    placeholder="Role"
                    className="rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                  />
                  <input
                    value={ex.company}
                    onChange={(e) => updateListItem('experience', i, 'company', e.target.value)}
                    placeholder="Company"
                    className="rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                  />
                  <div className="flex min-w-0 gap-2">
                    <input
                      value={ex.duration}
                      onChange={(e) => updateListItem('experience', i, 'duration', e.target.value)}
                      placeholder="Duration"
                      className="min-w-0 flex-1 rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                    />
                    {form.experience.length > 1 && (
                      <button
                        type="button"
                        onClick={() => removeListItem('experience', i)}
                        aria-label="Remove experience"
                        className="text-[#94A3B8] hover:text-[#DC2626] cursor-pointer"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    )}
                  </div>
                </div>
                <textarea
                  rows={2}
                  value={ex.description}
                  onChange={(e) => updateListItem('experience', i, 'description', e.target.value)}
                  placeholder="Key responsibilities and tools used…"
                  className="w-full rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                />
              </div>
            ))}
          </div>

          <div className="card-surface rounded-2xl p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold text-[#0B1628]">Certifications</h2>
              <button
                type="button"
                onClick={() => addListItem('certifications', { name: '', issuer: '', year: '' })}
                className="inline-flex items-center gap-1 text-xs font-semibold text-[#1D63ED] cursor-pointer"
              >
                <Plus className="h-3.5 w-3.5" /> Add
              </button>
            </div>
            {form.certifications.map((c, i) => (
              <div key={i} className="grid gap-2 sm:grid-cols-3">
                <input
                  value={c.name}
                  onChange={(e) => updateListItem('certifications', i, 'name', e.target.value)}
                  placeholder="Certificate name"
                  className="rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                />
                <input
                  value={c.issuer}
                  onChange={(e) => updateListItem('certifications', i, 'issuer', e.target.value)}
                  placeholder="Issuer"
                  className="rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                />
                <div className="flex min-w-0 gap-2">
                  <input
                    value={c.year}
                    onChange={(e) => updateListItem('certifications', i, 'year', e.target.value)}
                    placeholder="Year"
                    className="min-w-0 flex-1 rounded-lg border border-[#DCE3EC] px-2.5 py-1.5 text-sm"
                  />
                  {form.certifications.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeListItem('certifications', i)}
                      aria-label="Remove certification"
                      className="text-[#94A3B8] hover:text-[#DC2626] cursor-pointer"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>

          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-2 rounded-xl bg-[#1D63ED] px-6 py-3 text-sm font-semibold text-white hover:bg-[#1752C9] disabled:opacity-60 cursor-pointer"
          >
            <Save className="h-4 w-4" />
            {saving ? 'Saving…' : 'Save Resume to Account'}
          </button>
        </form>

        {/* Live printable preview */}
        <div className="xl:col-span-5">
          <div className="sticky top-20 rounded-2xl border border-[#DCE3EC] bg-white p-7 shadow-md print:border-0 print:shadow-none">
            <div className="border-b border-[#0B1628] pb-3">
              <h2 className="text-xl font-extrabold text-[#0B1628]">
                {form.personal_info.full_name || 'Your Full Name'}
              </h2>
              <p className="mt-1 text-xs text-[#475569]">
                {[form.personal_info.email, form.personal_info.phone, form.personal_info.location]
                  .filter(Boolean)
                  .join(' • ') || 'email@example.com • Phone • Location'}
              </p>
            </div>

            {form.summary && (
              <div className="mt-4">
                <h3 className="text-[11px] font-bold uppercase tracking-wider text-[#1D63ED]">Summary</h3>
                <p className="mt-1 text-xs leading-relaxed text-[#334155]">{form.summary}</p>
              </div>
            )}

            {techList.length > 0 && (
              <div className="mt-4">
                <h3 className="text-[11px] font-bold uppercase tracking-wider text-[#1D63ED]">Technical Skills</h3>
                <p className="mt-1 text-xs text-[#0B1628]">{techList.join(' • ')}</p>
              </div>
            )}

            {form.education.some((e) => e.institution || e.degree) && (
              <div className="mt-4">
                <h3 className="text-[11px] font-bold uppercase tracking-wider text-[#1D63ED]">Education</h3>
                {form.education.map((e, i) => (
                  <div key={i} className="mt-1 text-xs text-[#334155]">
                    <p className="font-semibold text-[#0B1628]">{e.institution}</p>
                    <p>
                      {e.degree} {e.end_year && `(${e.end_year})`} {e.grade && `• ${e.grade}`}
                    </p>
                  </div>
                ))}
              </div>
            )}

            {form.projects.some((p) => p.title || p.description) && (
              <div className="mt-4">
                <h3 className="text-[11px] font-bold uppercase tracking-wider text-[#1D63ED]">Projects</h3>
                {form.projects.map((p, i) => (
                  <div key={i} className="mt-1.5 text-xs text-[#334155]">
                    <p className="font-semibold text-[#0B1628]">
                      {p.title} {p.tech_stack && <span className="font-normal text-[#64748B]">({p.tech_stack})</span>}
                    </p>
                    <p className="mt-0.5 leading-relaxed">{p.description}</p>
                  </div>
                ))}
              </div>
            )}

            {form.experience.some((ex) => ex.role || ex.company) && (
              <div className="mt-4">
                <h3 className="text-[11px] font-bold uppercase tracking-wider text-[#1D63ED]">Experience</h3>
                {form.experience.map((ex, i) => (
                  <div key={i} className="mt-1.5 text-xs text-[#334155]">
                    <p className="font-semibold text-[#0B1628]">
                      {ex.role} {ex.company && `— ${ex.company}`} {ex.duration && `(${ex.duration})`}
                    </p>
                    <p className="mt-0.5 leading-relaxed">{ex.description}</p>
                  </div>
                ))}
              </div>
            )}

            {form.certifications.some((c) => c.name) && (
              <div className="mt-4">
                <h3 className="text-[11px] font-bold uppercase tracking-wider text-[#1D63ED]">Certifications</h3>
                <ul className="mt-1 space-y-1 text-xs text-[#334155]">
                  {form.certifications
                    .filter((c) => c.name)
                    .map((c, i) => (
                      <li key={i}>
                        {c.name} {c.issuer && `— ${c.issuer}`} {c.year && `(${c.year})`}
                      </li>
                    ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
