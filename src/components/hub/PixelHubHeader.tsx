import { Cpu, Globe, ShieldCheck } from 'lucide-react';
import i18nJson from '../../data/i18n.json';
import type { I18nData } from '../../types/data';
import { useHubStore, type HubPillar } from '../../stores/useHubStore';
import { useSettingsStore } from '../../stores/useSettingsStore';
import {
  PixelHistoryIcon,
  PixelMatchdayIcon,
  PixelStadiumIcon,
  PixelTrophyIcon,
} from './PixelSprites';

const i18n = i18nJson as I18nData;

const PILLAR_ORDER: HubPillar[] = ['stadium', 'matchday', 'history', 'honours'];

function renderPillarIcon(pillar: HubPillar) {
  switch (pillar) {
    case 'stadium':
      return <PixelStadiumIcon className="h-7 w-7 shrink-0" />;
    case 'matchday':
      return <PixelMatchdayIcon className="h-7 w-7 shrink-0" />;
    case 'history':
      return <PixelHistoryIcon className="h-7 w-7 shrink-0" />;
    case 'honours':
      return <PixelTrophyIcon className="h-7 w-7 shrink-0" />;
  }
}

/**
 * Desktop-first top banner and 4-pillar navigation bar styled with crisp Pixel Art frames.
 */
export function PixelHubHeader() {
  const language = useSettingsStore((s) => s.language);
  const toggleLanguage = useSettingsStore((s) => s.toggleLanguage);
  const activePillar = useHubStore((s) => s.activePillar);
  const setActivePillar = useHubStore((s) => s.setActivePillar);

  const t = i18n[language];

  return (
    <header className="mx-auto w-full max-w-[1280px] px-4 pt-4 sm:px-6">
      <div className="pixel-panel-crimson p-4 sm:p-5">
        {/* Brand Row + Hardware / Non-Commercial Status */}
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div className="flex items-start gap-3">
            <div className="pixel-panel-gold shrink-0 p-2">
              <PixelStadiumIcon className="h-9 w-9" />
            </div>
            <div>
              <h1 className="font-pixel text-sm leading-relaxed text-cream sm:text-base">
                {t.siteTitle}
              </h1>
              <p className="mt-1 font-mono text-xs text-gold">{t.hub.brandSubtitle}</p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <span className="pixel-badge border-turf text-emerald-300">
              <Cpu className="h-3.5 w-3.5 shrink-0" />
              {t.hub.igpuBadge}
            </span>
            <span className="pixel-badge border-gold text-gold">
              <ShieldCheck className="h-3.5 w-3.5 shrink-0" />
              {t.hub.nonCommercialTag}
            </span>
            <button
              type="button"
              onClick={toggleLanguage}
              className="pixel-btn px-3 py-1.5 font-mono text-xs font-bold"
              aria-label={t.languageLabel}
            >
              <Globe className="h-3.5 w-3.5" />
              {language.toUpperCase()}
            </button>
          </div>
        </div>

        {/* Batch Status Strip */}
        <div className="mt-3 border-t-2 border-[#2D3548] pt-3 text-xs text-neutral-300">
          <span className="font-mono font-bold text-crimson">[{t.phaseBadge}]</span>{' '}
          <span>{t.phaseSummary}</span>
        </div>

        {/* 4-Pillar Navigation Tabs (Desktop 4-column grid) */}
        <nav
          aria-label="4-Pillar Hub Navigation"
          className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4"
        >
          {PILLAR_ORDER.map((pillar) => {
            const info = t.hub.pillars[pillar];
            const active = activePillar === pillar;
            return (
              <button
                key={pillar}
                type="button"
                onClick={() => setActivePillar(pillar)}
                aria-pressed={active}
                className={`pixel-btn flex h-full items-start justify-start p-3 text-left ${
                  active
                    ? 'border-gold bg-[#26161B] text-cream ring-2 ring-gold/40'
                    : 'bg-[#141824] text-neutral-300'
                }`}
              >
                {renderPillarIcon(pillar)}
                <span className="min-w-0">
                  <span
                    className={`block font-retro text-sm font-bold ${
                      active ? 'text-gold' : 'text-cream'
                    }`}
                  >
                    {info.label}
                  </span>
                  <span className="mt-0.5 block text-xs leading-snug text-neutral-400">
                    {info.desc}
                  </span>
                </span>
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
