import { AlertTriangle, ExternalLink, Info, ShieldCheck, Sparkles, X } from 'lucide-react';
import i18nJson from '../../data/i18n.json';
import type { I18nData } from '../../types/data';
import { useSettingsStore } from '../../stores/useSettingsStore';
import { useTourStore } from '../../stores/useTourStore';

const i18n = i18nJson as I18nData;

/**
 * Interactive Phase 4 HUD prompt & Exhibit Inspection Modal:
 * displays localized VI/EN details, `sourceUrl` citation, and amber `"verify: true"` notice.
 */
export function InspectModal() {
  const language = useSettingsStore((s) => s.language);
  const nearbyExhibit = useTourStore((s) => s.nearbyExhibit);
  const inspectedExhibit = useTourStore((s) => s.inspectedExhibit);
  const openInspectModal = useTourStore((s) => s.openInspectModal);
  const closeInspectModal = useTourStore((s) => s.closeInspectModal);

  const t = i18n[language];

  if (!inspectedExhibit && nearbyExhibit) {
    const nearTitle = language === 'vi' ? nearbyExhibit.titleVi : nearbyExhibit.titleEn;
    return (
      <div className="pointer-events-auto fixed bottom-16 left-1/2 z-30 -translate-x-1/2">
        <button
          type="button"
          onClick={() => openInspectModal(nearbyExhibit)}
          className="inline-flex items-center gap-2.5 rounded-full border border-gold bg-neutral-950/95 px-4 py-2 text-xs font-medium text-white shadow-2xl backdrop-blur-md transition hover:border-crimson hover:bg-neutral-900"
        >
          <Sparkles className="h-3.5 w-3.5 text-gold" />
          <span className="max-w-[200px] truncate font-semibold text-gold">{nearTitle}</span>
          <span className="rounded-full bg-crimson px-2 py-0.5 text-[10px] font-bold text-white">
            {t.inspect.promptHint}
          </span>
        </button>
      </div>
    );
  }

  if (!inspectedExhibit) return null;

  const title = language === 'vi' ? inspectedExhibit.titleVi : inspectedExhibit.titleEn;
  const subtitle =
    language === 'vi' ? inspectedExhibit.subtitleVi : inspectedExhibit.subtitleEn;
  const body = language === 'vi' ? inspectedExhibit.bodyVi : inspectedExhibit.bodyEn;
  const extra = language === 'vi' ? inspectedExhibit.extraVi : inspectedExhibit.extraEn;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={title}
      onClick={closeInspectModal}
      onPointerDown={(e) => e.stopPropagation()}
      className="pointer-events-auto fixed inset-0 z-40 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-lg rounded-2xl border border-gold/50 bg-[#101218] p-5 text-neutral-100 shadow-2xl"
      >
        <div className="flex items-start justify-between gap-3">
          <div>
            <span className="inline-flex items-center gap-1 rounded-full border border-crimson/60 bg-crimson/20 px-2.5 py-0.5 font-mono text-[10px] uppercase tracking-wider text-gold">
              <Info className="h-3 w-3" />
              {inspectedExhibit.category}
            </span>
            <h2 className="mt-2 text-lg font-bold tracking-tight text-white">{title}</h2>
            {subtitle && (
              <p className="mt-0.5 text-xs font-medium text-gold/90">{subtitle}</p>
            )}
          </div>
          <button
            type="button"
            onClick={closeInspectModal}
            className="inline-flex items-center gap-1 rounded-lg border border-neutral-700 bg-neutral-900 px-2.5 py-1 text-xs text-neutral-300 transition hover:border-gold hover:text-white"
          >
            <X className="h-3.5 w-3.5" />
            {t.inspect.closeLabel}
          </button>
        </div>

        {/* Rule 5 Verification Status Badge */}
        <div className="mt-3">
          {inspectedExhibit.verify ? (
            <span className="inline-flex items-center gap-1.5 rounded-lg border border-amber-500/60 bg-amber-950/50 px-2.5 py-1 text-[11px] font-medium text-amber-300">
              <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
              {t.inspect.verifyBadge}
            </span>
          ) : (
            <span className="inline-flex items-center gap-1.5 rounded-lg border border-emerald-600/50 bg-emerald-950/40 px-2.5 py-1 text-[11px] font-medium text-emerald-300">
              <ShieldCheck className="h-3.5 w-3.5 shrink-0" />
              {t.inspect.verifiedBadge}
            </span>
          )}
        </div>

        <p className="mt-4 text-sm leading-relaxed text-neutral-200">{body}</p>

        {extra && (
          <div className="mt-3 rounded-xl border border-neutral-800 bg-neutral-900/80 px-3.5 py-2.5 text-xs text-neutral-300">
            {extra}
          </div>
        )}

        <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-neutral-800 pt-3">
          <a
            href={inspectedExhibit.sourceUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-sky-300 underline decoration-sky-500/50 underline-offset-4 hover:text-sky-200"
          >
            <ExternalLink className="h-3.5 w-3.5" />
            {t.inspect.sourceLabel}
          </a>

          <button
            type="button"
            onClick={closeInspectModal}
            className="rounded-lg bg-crimson px-3.5 py-1.5 text-xs font-semibold text-white transition hover:bg-crimson/85"
          >
            {t.inspect.closeLabel}
          </button>
        </div>
      </div>
    </div>
  );
}
