import { useState } from 'react';
import { AlertTriangle, ExternalLink, ShieldCheck, Trophy } from 'lucide-react';
import i18nJson from '../../data/i18n.json';
import trophiesJson from '../../data/trophies.json';
import type { I18nData, TrophyData } from '../../types/data';
import { useSettingsStore } from '../../stores/useSettingsStore';
import { PixelTrophySprite } from './PixelSprites';

const i18n = i18nJson as I18nData;
const trophies = trophiesJson as TrophyData[];

type CategoryFilter = 'all' | 'domestic' | 'european' | 'global';

/**
 * Pillar 4 view: full Pixel Art Trophy Cabinet showing domestic, European, and global
 * honours read from `src/data/trophies.json` with Rule 5 verification badges.
 */
export function HonoursPillarView() {
  const language = useSettingsStore((s) => s.language);
  const [filter, setFilter] = useState<CategoryFilter>('all');

  const t = i18n[language];
  const u = t.hub.honoursUI;

  const totalCount = trophies.reduce((sum, item) => sum + item.count, 0);
  const domesticCount = trophies
    .filter((item) => (item.category ?? 'domestic') === 'domestic')
    .reduce((sum, item) => sum + item.count, 0);
  const europeanCount = trophies
    .filter((item) => item.category === 'european')
    .reduce((sum, item) => sum + item.count, 0);
  const globalCount = trophies
    .filter((item) => item.category === 'global')
    .reduce((sum, item) => sum + item.count, 0);

  const visibleTrophies =
    filter === 'all'
      ? trophies
      : trophies.filter((item) => (item.category ?? 'domestic') === filter);

  const filterButtons: { key: CategoryFilter; label: string }[] = [
    { key: 'all', label: u.filterAll },
    { key: 'domestic', label: u.filterDomestic },
    { key: 'european', label: u.filterEuropean },
    { key: 'global', label: u.filterGlobal },
  ];

  return (
    <section className="mx-auto mt-5 w-full max-w-[1280px] space-y-5 px-4 sm:px-6">
      {/* Pixel Trophy Summary Banner */}
      <div className="pixel-panel-gold p-5 sm:p-6">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h2 className="inline-flex items-center gap-2 font-retro text-2xl font-bold text-gold">
              <Trophy className="h-6 w-6 text-crimson" />
              {u.cabinetTitle}
            </h2>
            <p className="mt-1 font-mono text-xs text-neutral-300">
              {u.honoursBreakdown}: {u.filterDomestic} ({domesticCount}) · {u.filterEuropean} (
              {europeanCount}) · {u.filterGlobal} ({globalCount})
            </p>
          </div>

          <div className="pixel-panel-crimson px-5 py-3 text-center">
            <p className="font-mono text-[11px] uppercase text-neutral-300">
              {u.totalTitlesLabel}
            </p>
            <p className="mt-1 font-pixel text-xl text-gold">{totalCount}</p>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap gap-2 border-t-2 border-[#2D3548] pt-4">
          {filterButtons.map((btn) => (
            <button
              key={btn.key}
              type="button"
              onClick={() => setFilter(btn.key)}
              className={`pixel-btn px-3 py-1.5 font-mono text-xs ${
                filter === btn.key ? 'pixel-btn-gold' : ''
              }`}
            >
              {btn.label}
            </button>
          ))}
        </div>
      </div>

      {/* Pixel Art Trophy Cards Grid */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
        {visibleTrophies.map((trophy) => (
          <article
            key={trophy.id}
            className="pixel-panel flex flex-col justify-between bg-[#10141F] p-5"
          >
            <div>
              <div className="flex items-center justify-between gap-2">
                <span className="pixel-badge border-gold text-gold">{trophy.competition}</span>
                <span className="font-pixel text-base text-gold">
                  {t.inspect.countLabel}: {trophy.count}
                </span>
              </div>

              <div className="my-3 flex items-center justify-center border-2 border-[#2D3548] bg-[#0B0D12] py-3">
                <PixelTrophySprite category={trophy.category ?? 'domestic'} />
              </div>

              <h3 className="font-retro text-base font-bold text-cream">
                {language === 'vi' ? trophy.titleVi : trophy.titleEn}
              </h3>
              <p className="mt-1 font-mono text-[11px] text-amber-300">{trophy.yearsLabel}</p>
              <p className="mt-2 text-xs leading-relaxed text-neutral-300">
                {language === 'vi' ? trophy.summaryVi : trophy.summaryEn}
              </p>
            </div>

            <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t-2 border-[#2D3548] pt-3">
              <span
                className={`pixel-badge ${
                  trophy.verify
                    ? 'border-amber-500 text-amber-300'
                    : 'border-emerald-500 text-emerald-300'
                }`}
              >
                {trophy.verify ? (
                  <AlertTriangle className="h-3 w-3" />
                ) : (
                  <ShieldCheck className="h-3 w-3" />
                )}
                {trophy.verify ? t.inspect.verifyBadge : t.inspect.verifiedBadge}
              </span>
              <a
                href={trophy.sourceUrl}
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
    </section>
  );
}
