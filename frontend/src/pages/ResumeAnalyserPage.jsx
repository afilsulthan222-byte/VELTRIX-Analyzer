import { useEffect, useState } from 'react';
import { FileSearch, Trash2, UploadCloud } from 'lucide-react';
import { api, extractErrorMessage } from '../services/api';

export function ResumeAnalyserPage() {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [resumes, setResumes] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/resumes').then(({ data }) => setResumes(data)).catch(() => {});
  }, []);

  async function handleUpload(e) {
    e.preventDefault();
    if (!file) return;
    setUploading(true);
    setError('');
    try {
      const fd = new FormData();
      fd.append('file', file);
      // Let Axios/browser set multipart boundary automatically
      const { data } = await api.post('/resumes/upload', fd);
      setResult(data);
      setResumes((prev) => [data, ...prev]);
      setFile(null);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(id) {
    try {
      await api.delete(`/resumes/${id}`);
      setResumes((prev) => prev.filter((r) => r.id !== id));
      if (result?.id === id) setResult(null);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <p className="text-xs font-bold uppercase tracking-wider text-[#1D63ED]">Resume Analyser</p>
        <h1 className="mt-1 text-2xl font-extrabold text-[#0B1628]">Upload & Inspect Evidence</h1>
        <p className="mt-1 text-sm text-[#475569]">
          Supports text-based PDF and DOCX files (max 5 MB). Extracted skills always display supporting text.
        </p>
      </div>

      <form onSubmit={handleUpload} className="card-surface rounded-2xl p-6">
        <label className="flex flex-col items-center justify-center rounded-xl border-2 border-dashed border-[#CBD5E1] bg-[#F8FAFC] p-8 text-center cursor-pointer hover:border-[#1D63ED]">
          <UploadCloud className="h-8 w-8 text-[#1D63ED]" />
          <span className="mt-2 text-sm font-semibold text-[#0B1628]">
            {file ? file.name : 'Choose a PDF or DOCX resume'}
          </span>
          <span className="mt-1 text-xs text-[#64748B]">
            Files are validated, never executed, and can be deleted anytime.
          </span>
          <input
            type="file"
            accept=".pdf,.docx"
            className="hidden"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
          />
        </label>
        {error && (
          <div className="mt-4 rounded-xl border border-[#FECACA] bg-[#FEF2F2] p-3 text-xs text-[#991B1B]">
            {error}
          </div>
        )}
        <button
          type="submit"
          disabled={!file || uploading}
          className="mt-4 inline-flex items-center gap-2 rounded-xl bg-[#1D63ED] px-5 py-2.5 text-sm font-semibold text-white hover:bg-[#1752C9] disabled:opacity-50 cursor-pointer"
        >
          <FileSearch className="h-4 w-4" />
          {uploading ? 'Extracting & analysing…' : 'Upload & Analyse'}
        </button>
      </form>

      {result && (
        <div className="card-surface rounded-2xl p-6 space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E5EBF2] pb-3">
            <div>
              <h2 className="text-lg font-bold text-[#0B1628]">{result.title}</h2>
              <p className="text-xs text-[#64748B]">
                Completion: {result.completion_pct}% • Mode: {result.ai_mode}
              </p>
            </div>
            <span className="rounded-full bg-[#ECFEFF] px-3 py-1 text-xs font-semibold text-[#0E7490]">
              {result.technical_skills?.length || 0} skills detected
            </span>
          </div>

          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-[#64748B]">
              Skill Evidence Snippets
            </h3>
            {Object.keys(result.extracted_evidence || {}).length > 0 ? (
              <div className="mt-3 space-y-2">
                {Object.entries(result.extracted_evidence).map(([skill, snippets]) => (
                  <div key={skill} className="rounded-xl border border-[#E5EBF2] bg-[#F8FAFC] p-3">
                    <span className="text-sm font-bold text-[#0B1628]">{skill}</span>
                    <p className="mt-1 text-xs text-[#475569]">“{snippets[0]}”</p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="mt-2 text-sm text-[#64748B]">No dictionary skills matched.</p>
            )}
          </div>

          {result.missing_sections?.length > 0 && (
            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-[#64748B]">Missing Information</h3>
              <div className="mt-2 flex flex-wrap gap-2">
                {result.missing_sections.map((m) => (
                  <span key={m} className="rounded-full bg-[#FEF3C7] px-3 py-1 text-xs font-semibold text-[#92400E]">
                    {m}
                  </span>
                ))}
              </div>
            </div>
          )}

          {result.recommendations?.length > 0 && (
            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-[#64748B]">Recommendations</h3>
              <ul className="mt-2 space-y-1.5 text-sm text-[#334155] list-disc pl-5">
                {result.recommendations.map((rec, i) => (
                  <li key={i}>{rec}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {resumes.length > 0 && (
        <div className="card-surface rounded-2xl p-6">
          <h2 className="text-base font-bold text-[#0B1628]">Your Saved Resumes</h2>
          <div className="mt-4 space-y-2">
            {resumes.map((r) => (
              <div
                key={r.id}
                className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-[#E5EBF2] px-4 py-3"
              >
                <div>
                  <p className="text-sm font-semibold text-[#0B1628]">{r.title}</p>
                  <p className="text-xs text-[#64748B]">
                    Source: {r.source} • {r.completion_pct}% complete • {r.technical_skills?.length || 0} skills
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setResult(r)}
                    className="rounded-lg border border-[#DCE3EC] px-3 py-1 text-xs font-semibold text-[#1D63ED] hover:bg-[#EFF6FF] cursor-pointer"
                  >
                    Inspect
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDelete(r.id)}
                    className="rounded-lg border border-[#FECACA] px-2.5 py-1 text-xs text-[#DC2626] hover:bg-[#FEF2F2] cursor-pointer"
                    title="Delete resume and file"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
