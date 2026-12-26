import { ArrowLeft, Clock } from 'lucide-react';
import { Button } from '../components/Button';

/**
 * Honest placeholder for routes scheduled in later phases.
 * Ensures zero fake forms, dummy processing results, or broken buttons.
 */
export function ComingSoonPage({ phase, title, description, plannedItems = [] }) {
  return (
    <section className="bg-[#F4F6F9] py-20">
      <div className="mx-auto max-w-2xl px-4 sm:px-6 lg:px-8">
        <div className="card-surface rounded-2xl p-8 sm:p-10">
          <div className="inline-flex items-center gap-2 rounded-full border border-[#BFDBFE] bg-[#EFF6FF] px-3 py-1 text-xs font-semibold text-[#1D4ED8]">
            <Clock className="h-3.5 w-3.5" />
            Coming soon • {phase}
          </div>

          <h1 className="mt-5 text-3xl font-extrabold tracking-tight text-[#0B1628]">
            {title}
          </h1>
          <p className="mt-3 text-[15px] leading-relaxed text-[#475569]">
            {description}
          </p>

          {plannedItems.length > 0 && (
            <div className="mt-7 rounded-xl border border-[#E5EBF2] bg-[#F8FAFC] p-5">
              <p className="text-xs font-bold uppercase tracking-wider text-[#64748B]">
                Planned for this module
              </p>
              <ul className="mt-3 space-y-2 text-sm text-[#334155]">
                {plannedItems.map((item) => (
                  <li key={item} className="flex items-start gap-2.5">
                    <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-[#1D63ED]" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="mt-8 flex flex-wrap items-center gap-3">
            <Button to="/" variant="primary" size="md">
              <ArrowLeft className="h-4 w-4" />
              Back to Landing Page
            </Button>
            <a
              href="/#scoring"
              className="text-sm font-semibold text-[#1D63ED] hover:underline px-2 py-2"
            >
              Try Sample Scoring Demo
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}
