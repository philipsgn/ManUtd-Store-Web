import { useState } from 'react';
import {
  AlertTriangle,
  Calendar,
  ExternalLink,
  Newspaper,
  ShieldCheck,
  Table2,
} from 'lucide-react';
import i18nJson from '../../data/i18n.json';
import kitsJson from '../../data/kits.json';
import fixturesJson from '../../data/live/fixtures.json';
import standingsJson from '../../data/live/standings.json';
import newsJson from '../../data/live/news.json';
import type {
  I18nData,
  KitData,
  LiveFixturesData,
  LiveNewsData,
  LiveStandingsData,
} from '../../types/data';
import { useSettingsStore } from '../../stores/useSettingsStore';
import { PixelJerseySprite } from './PixelSprites';

const i18n = i18nJson as I18nData;
const kits = kitsJson as KitData[];
const fixtures = fixturesJson as LiveFixturesData;
const standings = standingsJson as LiveStandingsData;
const news = newsJson as LiveNewsData;

type KitFilter = 'all' | KitData['kitType'];

function formatDateBadge(iso: string): string {
  const parsed = Date.parse(iso);
  if (Number.isNaN(parsed)) return iso.slice(0, 16);
  return new Date(parsed).toISOString().slice(0, 16).replace('T', ' ');
}

/**
 * Pillar 2 view: automated Schedule Automation feeds (Fixtures, Standings, BBC RSS News)
 * paired with the non-commercial Historical Season Kits Gallery styled in crisp Pixel Art.
 */
export function MatchdayPillarView() {
  const language = useSettingsStore((s) => s.language);
  const [kitFilter, setKitFilter] = useState<KitFilter>('all');

  const t = i18n[language];
  const m = t.hub.matchdayUI;

  const filteredKits =
    kitFilter === 'all' ? kits : kits.filter((kit) => kit.kitType === kitFilter);

  const filterOptions: { key: KitFilter; label: string }[] = [
    { key: 'all', label: m.filterAll },
    { key: 'home', label: m.filterHome },
    { key: 'away', label: m.filterAway },
    { key: 'third', label: m.filterThird },
    { key: 'european', label: m.filterEuropean },
  ];

  const anyFallback = fixtures.isFallback || standings.isFallback || news.isFallback;

  return (
    <section className="mx-auto mt-5 w-full max-w-[1280px] space-y-5 px-4 sm:px-6">
      {/* Automation Status Strip */}
      {anyFallback && (
        <div className="pixel-panel-gold flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 text-xs text-cream">
          <span className="inline-flex items-center gap-2 font-mono text-gold">
            <AlertTriangle className="h-4 w-4 shrink-0" />
            {m.fallbackNotice}
          </span>
          <span className="font-mono text-neutral-300">
            {m.updatedLabel}: {formatDateBadge(fixtures.updatedAt)}
          </span>
        </div>
      )}

      {/* Top Desktop Grid: Fixtures + Standings */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
        {/* Fixtures */}
        <div className="pixel-panel p-4 sm:p-5 lg:col-span-6">
          <div className="flex items-center justify-between gap-2 border-b-2 border-[#2D3548] pb-3">
            <h2 className="inline-flex items-center gap-2 font-retro text-lg font-bold text-gold">
              <Calendar className="h-5 w-5 text-crimson" />
              {m.fixturesTitle}
            </h2>
            <span className="font-mono text-[11px] text-neutral-400">{fixtures.source}</span>
          </div>

          <div className="mt-3 space-y-2.5">
            {fixtures.items.map((item) => {
              const hasScore = item.homeScore !== null && item.awayScore !== null;
              return (
                <article
                  key={item.id}
                  className="pixel-panel flex flex-col gap-2 bg-[#10141F] p-3 sm:flex-row sm:items-center sm:justify-between"
                >
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="pixel-badge border-crimson text-gold">
                        {item.competition}
                      </span>
                      <span className="font-mono text-[11px] text-neutral-400">
                        {formatDateBadge(item.utcDate)}
                      </span>
                    </div>
                    <p className="mt-1.5 font-retro text-sm font-bold text-cream">
                      {item.homeTeam}{' '}
                      <span className="font-mono text-xs text-gold">
                        {hasScore ? `${item.homeScore} - ${item.awayScore}` : m.vsLabel}
                      </span>{' '}
                      {item.awayTeam}
                    </p>
                    <p className="font-mono text-[11px] text-neutral-400">{item.venue}</p>
                  </div>

                  <span
                    className={`pixel-badge shrink-0 self-start sm:self-center ${
                      item.status === 'FINISHED'
                        ? 'border-emerald-500 text-emerald-300'
                        : 'border-gold text-gold'
                    }`}
                  >
                    {item.status}
                  </span>
                </article>
              );
            })}
          </div>
        </div>

        {/* Standings */}
        <div className="pixel-panel p-4 sm:p-5 lg:col-span-6">
          <div className="flex items-center justify-between gap-2 border-b-2 border-[#2D3548] pb-3">
            <h2 className="inline-flex items-center gap-2 font-retro text-lg font-bold text-gold">
              <Table2 className="h-5 w-5 text-crimson" />
              {m.standingsTitle}
            </h2>
            <a
              href={standings.sourceUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 font-mono text-[11px] text-sky-300 underline hover:text-gold"
            >
              <ExternalLink className="h-3 w-3" />
              {standings.season}
            </a>
          </div>

          <div className="mt-3 overflow-x-auto">
            <table className="w-full border-collapse text-left font-mono text-xs">
              <thead>
                <tr className="border-b-2 border-[#2D3548] text-neutral-400">
                  <th className="px-2 py-2">{m.colPos}</th>
                  <th className="px-2 py-2">{m.colClub}</th>
                  <th className="px-2 py-2 text-right">{m.colPlayed}</th>
                  <th className="px-2 py-2 text-right">{m.colWon}</th>
                  <th className="px-2 py-2 text-right">{m.colDraw}</th>
                  <th className="px-2 py-2 text-right">{m.colLost}</th>
                  <th className="px-2 py-2 text-right">{m.colGd}</th>
                  <th className="px-2 py-2 text-right text-gold">{m.colPts}</th>
                </tr>
              </thead>
              <tbody>
                {standings.table.map((row) => (
                  <tr
                    key={`${row.position}-${row.team}`}
                    className={`border-b border-[#2D3548]/70 ${
                      row.isFocusClub ? 'bg-[#2C1419] font-bold text-gold' : 'text-neutral-200'
                    }`}
                  >
                    <td className="px-2 py-2">{row.position}</td>
                    <td className="px-2 py-2 font-retro">{row.team}</td>
                    <td className="px-2 py-2 text-right">{row.played}</td>
                    <td className="px-2 py-2 text-right">{row.won}</td>
                    <td className="px-2 py-2 text-right">{row.draw}</td>
                    <td className="px-2 py-2 text-right">{row.lost}</td>
                    <td className="px-2 py-2 text-right">
                      {row.goalDifference > 0 ? `+${row.goalDifference}` : row.goalDifference}
                    </td>
                    <td className="px-2 py-2 text-right text-gold">{row.points}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Latest News RSS Strip */}
      <div className="pixel-panel p-4 sm:p-5">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b-2 border-[#2D3548] pb-3">
          <h2 className="inline-flex items-center gap-2 font-retro text-lg font-bold text-gold">
            <Newspaper className="h-5 w-5 text-crimson" />
            {m.newsTitle}
          </h2>
          <span className="font-mono text-[11px] text-neutral-400">{news.source}</span>
        </div>

        <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
          {news.items.map((entry) => (
            <article
              key={entry.id}
              className="pixel-panel flex flex-col justify-between bg-[#10141F] p-4"
            >
              <div>
                <div className="flex items-center justify-between gap-2 font-mono text-[11px] text-neutral-400">
                  <span>{entry.source}</span>
                  <span>{formatDateBadge(entry.publishedAt)}</span>
                </div>
                <h3 className="mt-2 font-retro text-base font-bold text-cream">{entry.title}</h3>
                <p className="mt-1.5 text-xs leading-relaxed text-neutral-300">{entry.summary}</p>
              </div>
              <div className="mt-3 border-t border-[#2D3548] pt-2.5">
                <a
                  href={entry.sourceUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 font-mono text-xs text-sky-300 underline hover:text-gold"
                >
                  <ExternalLink className="h-3 w-3" />
                  {m.readMore}
                </a>
              </div>
            </article>
          ))}
        </div>
      </div>

      {/* Non-Commercial Season Kits Archive */}
      <div className="pixel-panel-crimson p-4 sm:p-5">
        <div className="flex flex-col gap-3 border-b-2 border-[#2D3548] pb-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h2 className="font-retro text-xl font-bold text-gold">{m.kitsTitle}</h2>
            <p className="mt-1 text-xs text-neutral-300">{t.kitArchive.nonCommercialBadge}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            {filterOptions.map((opt) => (
              <button
                key={opt.key}
                type="button"
                onClick={() => setKitFilter(opt.key)}
                className={`pixel-btn px-3 py-1.5 font-mono text-xs ${
                  kitFilter === opt.key ? 'pixel-btn-gold' : ''
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
          {filteredKits.map((kit) => {
            const [primary = '#DA291C', secondary = '#FFFFFF', trim = '#111827'] =
              kit.paletteColors;
            return (
              <article
                key={kit.id}
                className="pixel-panel flex flex-col justify-between bg-[#10141F] p-4"
              >
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <span className="pixel-badge border-gold text-gold">{kit.season}</span>
                    <div className="flex items-center gap-1">
                      {kit.paletteColors.map((hex) => (
                        <span
                          key={hex}
                          className="inline-block h-3.5 w-3.5 border border-black"
                          style={{ backgroundColor: hex }}
                          title={hex}
                        />
                      ))}
                    </div>
                  </div>

                  <div className="my-3 flex justify-center border-2 border-[#2D3548] bg-[#0B0D12] py-3">
                    <PixelJerseySprite primary={primary} secondary={secondary} trim={trim} />
                  </div>

                  <p className="font-mono text-[11px] uppercase text-gold">{kit.eraLabel}</p>
                  <h3 className="mt-1 font-retro text-sm font-bold text-cream">
                    {language === 'vi' ? kit.nameVi : kit.nameEn}
                  </h3>
                  <p className="mt-2 text-xs leading-relaxed text-neutral-300">
                    {language === 'vi' ? kit.designerNoteVi : kit.designerNoteEn}
                  </p>
                </div>

                <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t-2 border-[#2D3548] pt-3">
                  <span
                    className={`pixel-badge ${
                      kit.verify
                        ? 'border-amber-500 text-amber-300'
                        : 'border-emerald-500 text-emerald-300'
                    }`}
                  >
                    {kit.verify ? (
                      <AlertTriangle className="h-3 w-3" />
                    ) : (
                      <ShieldCheck className="h-3 w-3" />
                    )}
                    {kit.verify ? t.inspect.verifyBadge : t.inspect.verifiedBadge}
                  </span>
                  <a
                    href={kit.sourceUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 font-mono text-xs text-sky-300 underline hover:text-gold"
                  >
                    <ExternalLink className="h-3 w-3" />
                    {t.inspect.sourceLabel}
                  </a>
                </div>
              </article>
            );
          })}
        </div>
      </div>
    </section>
  );
}
