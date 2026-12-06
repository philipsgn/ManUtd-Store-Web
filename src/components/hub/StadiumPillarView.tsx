import { Cpu, Play } from 'lucide-react';
import i18nJson from '../../data/i18n.json';
import worldJson from '../../data/world.json';
import roomsJson from '../../data/rooms.json';
import type { I18nData, RoomData, WorldConfig } from '../../types/data';
import { useHubStore } from '../../stores/useHubStore';
import { useSettingsStore } from '../../stores/useSettingsStore';
import { PixelOldTraffordBanner } from './PixelSprites';

const i18n = i18nJson as I18nData;
const world = worldJson as WorldConfig;
const rooms = roomsJson as RoomData[];

/**
 * Pillar 1 view inside the 2D Pixel Art Hub:
 * previews the 1:1m stadium metrics and lazily mounts Three.js/Rapier only on user click.
 */
export function StadiumPillarView() {
  const language = useSettingsStore((s) => s.language);
  const pixelRetroFilter = useSettingsStore((s) => s.pixelRetroFilter);
  const reduceSeatDensity = useSettingsStore((s) => s.reduceSeatDensity);
  const togglePixelRetroFilter = useSettingsStore((s) => s.togglePixelRetroFilter);
  const toggleReduceSeatDensity = useSettingsStore((s) => s.toggleReduceSeatDensity);
  const launch3DTour = useHubStore((s) => s.launch3DTour);
  const t = i18n[language];

  const stats = [
    {
      label: t.hub.statsPitch,
      value: `${world.pitch.length}×${world.pitch.width}m`,
    },
    {
      label: t.hub.statsZones,
      value: `${rooms.length}`,
    },
    {
      label: t.hub.statsSeats,
      value: '73,981',
    },
    {
      label: t.hub.statsBundle,
      value: '3.961 MB',
    },
  ];

  return (
    <section className="mx-auto mt-5 w-full max-w-[1280px] px-4 sm:px-6">
      <div className="pixel-panel grid grid-cols-1 gap-6 p-5 lg:grid-cols-12 lg:p-6">
        {/* Left: Crisp Pixel Art Stadium & Exterior Campus Illustration */}
        <div className="lg:col-span-7">
          <div className="pixel-panel-gold overflow-hidden bg-[#0E1320] p-2">
            <PixelOldTraffordBanner className="h-auto w-full" />
          </div>
          <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
            {stats.map((stat) => (
              <div key={stat.label} className="pixel-panel bg-[#10141F] p-3">
                <p className="font-mono text-[11px] text-neutral-400">{stat.label}</p>
                <p className="mt-1 font-pixel text-sm text-gold">{stat.value}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Right: Hero Description & Lazy 3D Mount Trigger */}
        <div className="flex flex-col justify-between gap-5 lg:col-span-5">
          <div>
            <span className="pixel-badge border-crimson text-crimson">
              {t.hub.pillars.stadium.label}
            </span>
            <h2 className="mt-3 font-retro text-2xl font-bold tracking-tight text-cream sm:text-3xl">
              {t.hub.stadiumHeroTitle}
            </h2>
            <p className="mt-3 text-sm leading-relaxed text-neutral-300">
              {t.hub.stadiumHeroBody}
            </p>
          </div>

          <div className="space-y-3">
            <div className="pixel-panel border-turf bg-[#0F1B17] p-3.5 text-xs leading-relaxed text-emerald-200">
              <div className="flex items-start gap-2">
                <Cpu className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" />
                <span>{t.hub.igpuSafeNote}</span>
              </div>
            </div>

            <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
              <button
                type="button"
                onClick={togglePixelRetroFilter}
                aria-pressed={pixelRetroFilter}
                className={`pixel-btn px-3 py-2 font-mono text-xs ${
                  pixelRetroFilter ? 'pixel-btn-gold' : ''
                }`}
              >
                {pixelRetroFilter ? t.hud.pixelFilterOn : t.hud.pixelFilterOff}
              </button>
              <button
                type="button"
                onClick={toggleReduceSeatDensity}
                aria-pressed={reduceSeatDensity}
                className={`pixel-btn px-3 py-2 font-mono text-xs ${
                  reduceSeatDensity ? 'border-emerald-500 text-emerald-300' : ''
                }`}
              >
                {reduceSeatDensity ? t.hud.seatLodLight : t.hud.seatLodFull}
              </button>
            </div>

            <button
              type="button"
              onClick={launch3DTour}
              className="pixel-btn pixel-btn-primary w-full px-5 py-4 font-pixel text-xs tracking-wide sm:text-sm"
            >
              <Play className="h-4 w-4 fill-current" />
              {t.hub.launch3DBtn}
            </button>
          </div>
        </div>
      </div>
    </section>
  );
}
