import { useState } from 'react';
import { AlertTriangle, Clock, ExternalLink, Flame, ShieldCheck } from 'lucide-react';
import i18nJson from '../../data/i18n.json';
import historyJson from '../../data/history.json';
import munichJson from '../../data/munich.json';
import type { HistoryMilestone, I18nData, MunichItem } from '../../types/data';
import { useSettingsStore } from '../../stores/useSettingsStore';

const i18n = i18nJson as I18nData;
const milestones = [...(historyJson as HistoryMilestone[])].sort((a, b) => a.year - b.year);
const munichItems = munichJson as MunichItem[];

/**
 * Pillar 3 view: chronological 1878 -> present Club Chronicle plus dedicated
 * Munich 1958 Memorial tribute, backed 100% by JSON with citations and verify flags.
 */
export function HistoryPillarView() {
  const language = useSettingsStore((s) => s.language);
  const [selectedEra, setSelectedEra] = useState<string>('ALL');

  const t = i18n[language];
  const h = t.hub.historyUI;

  const eras = Array.from(new Set(milestones.map((m) => m.era)));
  const visibleMilestones =
    selectedEra === 'ALL' ? milestones : milestones.filter((m) => m.era === selectedEra);

  return (
    <section className="mx-auto mt-5 w-full max-w-[1280px] space-y-5 px-4 sm:px-6">
      {/* Chronological 1878+ Timeline */}
      <div className="pixel-panel p-5 sm:p-6">
        <div className="flex flex-col gap-3 border-b-2 border-[#2D3548] pb-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h2 className="inline-flex items-center gap-2 font-retro text-2xl font-bold text-gold">
              <Clock className="h-6 w-6 text-crimson" />
              {h.timelineTitle}
            </h2>
            <p className="mt-1 font-mono text-xs text-emerald-300">
              {visibleMilestones.length} {h.milestonesCount}
            </p>
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => setSelectedEra('ALL')}
              className={`pixel-btn px-3 py-1.5 font-mono text-xs ${
                selectedEra === 'ALL' ? 'pixel-btn-gold' : ''
              }`}
            >
              {h.filterAllEras}
            </button>
            {eras.map((era) => (
              <button
                key={era}
                type="button"
                onClick={() => setSelectedEra(era)}
                className={`pixel-btn px-3 py-1.5 font-mono text-xs ${
                  selectedEra === era ? 'pixel-btn-gold' : ''
                }`}
              >
                {era}
              </button>
            ))}
          </div>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
          {visibleMilestones.map((item) => (
            <article
              key={item.id}
              className="pixel-panel flex flex-col justify-between bg-[#10141F] p-4"
            >
              <div>
                <div className="flex items-center justify-between gap-2">
                  <span className="pixel-badge border-gold font-pixel text-xs text-gold">
                    {item.year}
                  </span>
                  <span className="pixel-badge border-crimson text-neutral-200">{item.era}</span>
                </div>
                <h3 className="mt-3 font-retro text-base font-bold text-cream">
                  {language === 'vi' ? item.titleVi : item.titleEn}
                </h3>
                <p className="mt-2 text-xs leading-relaxed text-neutral-300">
                  {language === 'vi' ? item.summaryVi : item.summaryEn}
                </p>
              </div>

              <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t-2 border-[#2D3548] pt-3">
                <span
                  className={`pixel-badge ${
                    item.verify
                      ? 'border-amber-500 text-amber-300'
                      : 'border-emerald-500 text-emerald-300'
                  }`}
                >
                  {item.verify ? (
                    <AlertTriangle className="h-3 w-3" />
                  ) : (
                    <ShieldCheck className="h-3 w-3" />
                  )}
                  {item.verify ? t.inspect.verifyBadge : t.inspect.verifiedBadge}
                </span>
                <a
                  href={item.sourceUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 font-mono text-xs text-sky-300 underline hover:text-gold"
                >
                  <ExternalLink className="h-3 w-3" />
                  {t.inspect.sourceLabel}
                </a>
              </div>
            </article>
          ))}
        </div>
      </div>

      {/* Dedicated Munich 1958 Memorial Section */}
      <div className="pixel-panel-crimson bg-[#120E12] p-5 sm:p-6">
        <div className="border-b-2 border-crimson/50 pb-3">
          <h2 className="inline-flex items-center gap-2 font-retro text-xl font-bold text-amber-300">
            <Flame className="h-5 w-5 text-crimson" />
            {h.munichTitle}
          </h2>
          <p className="mt-1 text-xs text-neutral-300">{h.munichSubtitle}</p>
        </div>

        <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
          {munichItems.map((item) => (
            <article key={item.id} className="pixel-panel flex flex-col justify-between p-4">
              <div>
                <span className="pixel-badge border-amber-400 text-amber-200">{item.date}</span>
                <h3 className="mt-3 font-retro text-base font-bold text-cream">
                  {language === 'vi' ? item.titleVi : item.titleEn}
                </h3>
                <p className="mt-2 text-xs leading-relaxed text-neutral-200">
                  {language === 'vi' ? item.descriptionVi : item.descriptionEn}
                </p>
              </div>
              <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t-2 border-[#2D3548] pt-3">
                <span
                  className={`pixel-badge ${
                    item.verify
                      ? 'border-amber-500 text-amber-300'
                      : 'border-emerald-500 text-emerald-300'
                  }`}
                >
                  {item.verify ? t.inspect.verifyBadge : t.inspect.verifiedBadge}
                </span>
                <a
                  href={item.sourceUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 font-mono text-xs text-sky-300 underline hover:text-gold"
                >
                  <ExternalLink className="h-3 w-3" />
                  {t.inspect.sourceLabel}
                </a>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
