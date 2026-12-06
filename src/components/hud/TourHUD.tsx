import { memo, useState } from 'react';
import {
  ArrowLeft,
  Camera,
  ChevronDown,
  ChevronUp,
  Gamepad2,
  Globe,
  Layers,
  Loader2,
  MapPin,
  Moon,
  Ruler,
  ShieldCheck,
  SlidersHorizontal,
  Sun,
  Volume2,
  VolumeX,
} from 'lucide-react';
import worldJson from '../../data/world.json';
import roomsJson from '../../data/rooms.json';
import trophiesJson from '../../data/trophies.json';
import historyJson from '../../data/history.json';
import munichJson from '../../data/munich.json';
import lockersJson from '../../data/lockers.json';
import pressJson from '../../data/press.json';
import kitsJson from '../../data/kits.json';
import i18nJson from '../../data/i18n.json';
import type { I18nData, RoomData, WorldConfig } from '../../types/data';
import { useSettingsStore, type QualityLevel } from '../../stores/useSettingsStore';
import { useTourStore } from '../../stores/useTourStore';
import { useHubStore } from '../../stores/useHubStore';

const world = worldJson as WorldConfig;
const rooms = roomsJson as RoomData[];
const i18n = i18nJson as I18nData;

const QUALITY_ORDER: QualityLevel[] = ['auto', 'high', 'low'];

const PositionReadout = memo(function PositionReadout({ label }: { label: string }) {
  const playerPosition = useTourStore((s) => s.playerPosition);
  return (
    <span className="rounded bg-neutral-900 px-2 py-0.5 font-mono text-[10px] text-neutral-300 sm:text-[11px]">
      {label}: X {playerPosition[0].toFixed(1)} · Y {playerPosition[1].toFixed(1)} · Z{' '}
      {playerPosition[2].toFixed(1)}
    </span>
  );
});

const FpsBadge = memo(function FpsBadge({ label }: { label: string }) {
  const fps = useTourStore((s) => s.fps);
  const fpsColorClass =
    fps >= 50
      ? 'border-emerald-600/50 bg-emerald-950/80 text-emerald-300'
      : fps >= 30
        ? 'border-gold/50 bg-neutral-900 text-gold'
        : 'border-crimson/70 bg-crimson/25 text-red-200';

  return (
    <span
      className={`rounded border px-2 py-0.5 font-mono text-[10px] font-bold sm:text-[11px] ${fpsColorClass}`}
    >
      {fps} {label}
    </span>
  );
});

/**
 * Minimalist localized overlay HUD driving camera toggle, quality presets, isolated 4Hz
 * coordinates + 1Hz FPS badges, and collapsible specs without compositor blur overhead.
 */
export function TourHUD() {
  const [specsOpen, setSpecsOpen] = useState(false);

  const language = useSettingsStore((s) => s.language);
  const cameraMode = useSettingsStore((s) => s.cameraMode);
  const quality = useSettingsStore((s) => s.quality);
  const lightingMode = useSettingsStore((s) => s.lightingMode);
  const ambienceEnabled = useSettingsStore((s) => s.ambienceEnabled);
  const pixelRetroFilter = useSettingsStore((s) => s.pixelRetroFilter);
  const reduceSeatDensity = useSettingsStore((s) => s.reduceSeatDensity);
  const showMobileControls = useSettingsStore((s) => s.showMobileControls);

  const toggleLanguage = useSettingsStore((s) => s.toggleLanguage);
  const toggleCameraMode = useSettingsStore((s) => s.toggleCameraMode);
  const setQuality = useSettingsStore((s) => s.setQuality);
  const toggleLightingMode = useSettingsStore((s) => s.toggleLightingMode);
  const toggleAmbience = useSettingsStore((s) => s.toggleAmbience);
  const togglePixelRetroFilter = useSettingsStore((s) => s.togglePixelRetroFilter);
  const toggleReduceSeatDensity = useSettingsStore((s) => s.toggleReduceSeatDensity);
  const toggleMobileControls = useSettingsStore((s) => s.toggleMobileControls);

  const currentRoomId = useTourStore((s) => s.currentRoomId);
  const pointerLocked = useTourStore((s) => s.pointerLocked);
  const loadingCount = useTourStore((s) => s.loadingCount);
  const exit3DTour = useHubStore((s) => s.exit3DTour);

  const t = i18n[language];
  const currentRoom =
    rooms.find((r) => r.id === currentRoomId) ??
    rooms.find((r) => r.id === 'stadium-hub');
  const currentRoomName = currentRoom
    ? language === 'vi'
      ? currentRoom.nameVi
      : currentRoom.nameEn
    : currentRoomId;
  const totalLazyRooms = rooms.filter((r) => r.lazy).length;
  const verifyCount =
    trophiesJson.filter((x) => x.verify).length +
    historyJson.filter((x) => x.verify).length +
    munichJson.filter((x) => x.verify).length +
    lockersJson.filter((x) => x.verify).length +
    pressJson.filter((x) => x.verify).length +
    kitsJson.filter((x) => x.verify).length;

  const qualityText =
    quality === 'auto'
      ? t.hud.qualityAuto
      : quality === 'high'
        ? t.hud.qualityHigh
        : t.hud.qualityLow;

  const cycleQuality = () => {
    const nextIdx = (QUALITY_ORDER.indexOf(quality) + 1) % QUALITY_ORDER.length;
    setQuality(QUALITY_ORDER[nextIdx]);
  };

  return (
    <div className="pointer-events-none fixed inset-0 z-20 flex flex-col justify-between p-2.5 sm:p-5">
      {/* Top HUD Bar */}
      <div className="flex flex-wrap items-start justify-between gap-2 sm:gap-3">
        {/* Title, Disclaimer & Isolated Position + FPS Readout */}
        <div className="pointer-events-auto max-w-md rounded-xl border border-neutral-800 bg-neutral-950/95 px-3 py-2.5 sm:px-4 sm:py-3">
          <div className="flex flex-wrap items-center gap-1.5 sm:gap-2">
            <span className="inline-flex items-center gap-1.5 rounded-full border border-gold/40 bg-gold/10 px-2 py-0.5 text-[10px] font-semibold text-gold sm:px-2.5 sm:text-[11px]">
              <ShieldCheck className="h-3 w-3" />
              {t.phaseBadge}
            </span>
            <PositionReadout label={t.hud.positionLabel} />
            <FpsBadge label={t.hud.fpsLabel} />
          </div>
          <h1 className="mt-1 text-sm font-bold tracking-tight text-white sm:mt-1.5 sm:text-lg">
            {t.siteTitle}
          </h1>
          <p className="mt-0.5 text-[10px] leading-tight text-neutral-400 sm:text-[11px] sm:leading-snug">
            {t.fanDisclaimer}
          </p>
        </div>

        {/* Action Pills */}
        <div className="pointer-events-auto flex flex-wrap items-center gap-1.5 sm:gap-2">
          <button
            type="button"
            onClick={exit3DTour}
            className="inline-flex items-center gap-1.5 rounded-lg border border-gold bg-crimson px-2.5 py-1 text-[11px] font-bold text-white transition hover:bg-crimson/85 sm:px-3 sm:py-1.5 sm:text-xs"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            {t.hub.backToHub2D}
          </button>

          <button
            type="button"
            onClick={toggleCameraMode}
            className="inline-flex items-center gap-1.5 rounded-lg border border-neutral-700 bg-neutral-950/95 px-2.5 py-1 text-[11px] font-medium text-neutral-100 transition hover:border-gold hover:text-gold sm:px-3 sm:py-1.5 sm:text-xs"
          >
            <Camera className="h-3.5 w-3.5 text-crimson" />
            {t.hud.cameraModeLabel}:{' '}
            <span className="font-semibold text-gold">
              {cameraMode === 'first' ? t.controls.firstPerson : t.controls.thirdPerson}
            </span>
          </button>

          <button
            type="button"
            onClick={cycleQuality}
            className="inline-flex items-center gap-1.5 rounded-lg border border-neutral-700 bg-neutral-950/95 px-2.5 py-1 text-[11px] font-medium text-neutral-100 transition hover:border-gold hover:text-gold sm:px-3 sm:py-1.5 sm:text-xs"
          >
            <SlidersHorizontal className="h-3.5 w-3.5 text-gold" />
            {t.hud.qualityLabel}: {qualityText}
          </button>

          <button
            type="button"
            onClick={togglePixelRetroFilter}
            className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-[11px] font-medium transition sm:px-3 sm:py-1.5 sm:text-xs ${
              pixelRetroFilter
                ? 'border-gold bg-gold/20 text-gold'
                : 'border-neutral-700 bg-neutral-950/95 text-neutral-200 hover:border-gold hover:text-gold'
            }`}
          >
            {pixelRetroFilter ? t.hud.pixelFilterOn : t.hud.pixelFilterOff}
          </button>

          <button
            type="button"
            onClick={toggleReduceSeatDensity}
            className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-[11px] font-medium transition sm:px-3 sm:py-1.5 sm:text-xs ${
              reduceSeatDensity
                ? 'border-emerald-500 bg-emerald-950/60 text-emerald-300'
                : 'border-neutral-700 bg-neutral-950/95 text-neutral-200 hover:border-gold hover:text-gold'
            }`}
          >
            {reduceSeatDensity ? t.hud.seatLodLight : t.hud.seatLodFull}
          </button>

          <button
            type="button"
            onClick={toggleLightingMode}
            className="inline-flex items-center gap-1.5 rounded-lg border border-neutral-700 bg-neutral-950/95 px-2.5 py-1 text-[11px] font-medium text-neutral-100 transition hover:border-gold hover:text-gold sm:px-3 sm:py-1.5 sm:text-xs"
          >
            {lightingMode === 'day' ? (
              <Sun className="h-3.5 w-3.5 text-gold" />
            ) : (
              <Moon className="h-3.5 w-3.5 text-sky-300" />
            )}
            {lightingMode === 'day' ? t.hud.lightingDay : t.hud.lightingNight}
          </button>

          <button
            type="button"
            onClick={toggleAmbience}
            className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-[11px] font-medium transition sm:px-3 sm:py-1.5 sm:text-xs ${
              ambienceEnabled
                ? 'border-gold bg-gold/15 text-gold'
                : 'border-neutral-700 bg-neutral-950/95 text-neutral-300 hover:border-gold hover:text-gold'
            }`}
          >
            {ambienceEnabled ? (
              <Volume2 className="h-3.5 w-3.5" />
            ) : (
              <VolumeX className="h-3.5 w-3.5" />
            )}
            {ambienceEnabled ? t.hud.audioOn : t.hud.audioOff}
          </button>

          <div className="inline-flex items-center gap-1.5 rounded-lg border border-crimson/70 bg-neutral-950/95 px-2.5 py-1 text-[11px] font-semibold text-white sm:px-3 sm:py-1.5 sm:text-xs">
            <MapPin className="h-3.5 w-3.5 text-gold" />
            <span className="max-w-[160px] truncate">{currentRoomName}</span>
          </div>

          <button
            type="button"
            onClick={toggleMobileControls}
            className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-[11px] font-medium transition sm:px-3 sm:py-1.5 sm:text-xs ${
              showMobileControls
                ? 'border-crimson bg-crimson/20 text-white'
                : 'border-neutral-700 bg-neutral-950/95 text-neutral-200 hover:border-gold hover:text-gold'
            }`}
          >
            <Gamepad2 className="h-3.5 w-3.5" />
            {t.hud.mobilePadToggle}
          </button>

          <button
            type="button"
            onClick={toggleLanguage}
            className="inline-flex items-center gap-1.5 rounded-lg border border-neutral-700 bg-neutral-950/95 px-2.5 py-1 text-[11px] font-medium text-neutral-100 transition hover:border-gold hover:text-gold sm:px-3 sm:py-1.5 sm:text-xs"
          >
            <Globe className="h-3.5 w-3.5" />
            {language.toUpperCase()}
          </button>

          <button
            type="button"
            onClick={() => setSpecsOpen((v) => !v)}
            className="inline-flex items-center gap-1.5 rounded-lg border border-neutral-700 bg-neutral-950/95 px-2.5 py-1 text-[11px] font-medium text-neutral-100 transition hover:border-gold hover:text-gold sm:px-3 sm:py-1.5 sm:text-xs"
          >
            <Layers className="h-3.5 w-3.5 text-gold" />
            {t.hud.specsToggle}
            {specsOpen ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
          </button>
        </div>
      </div>

      {/* Collapsible Specs & 21-Zone Drawer */}
      {specsOpen && (
        <div className="pointer-events-auto mx-auto my-2 max-h-[65vh] w-full max-w-4xl overflow-y-auto rounded-xl border border-neutral-700 bg-neutral-950 p-5 shadow-2xl">
          <p className="text-xs text-neutral-300">{t.phaseSummary}</p>
          <p className="mt-1 text-xs text-gold">
            {t.verifyNotice} ({verifyCount})
          </p>

          <h2 className="mt-4 flex items-center gap-2 text-sm font-semibold text-white">
            <Ruler className="h-4 w-4 text-crimson" />
            {t.scaleTitle}
          </h2>
          <div className="mt-2 grid gap-2 sm:grid-cols-3 lg:grid-cols-5">
            <div className="rounded-lg border border-neutral-800 bg-neutral-900 p-2.5 text-xs">
              <div className="text-neutral-400">{t.metrics.pitchLabel}</div>
              <div className="mt-0.5 font-semibold text-white">
                {world.pitch.length}×{world.pitch.width}m
              </div>
            </div>
            <div className="rounded-lg border border-neutral-800 bg-neutral-900 p-2.5 text-xs">
              <div className="text-neutral-400">{t.metrics.playerHeightLabel}</div>
              <div className="mt-0.5 font-semibold text-white">
                {world.player.height}m (r={world.player.radius}m)
              </div>
            </div>
            <div className="rounded-lg border border-neutral-800 bg-neutral-900 p-2.5 text-xs">
              <div className="text-neutral-400">{t.metrics.doorMinLabel}</div>
              <div className="mt-0.5 font-semibold text-white">
                ≥ {world.doorwayMinWidth.toFixed(1)}m
              </div>
            </div>
            <div className="rounded-lg border border-neutral-800 bg-neutral-900 p-2.5 text-xs">
              <div className="text-neutral-400">{t.metrics.fpsTargetsLabel}</div>
              <div className="mt-0.5 font-semibold text-white">
                {world.performanceTargets.desktopFps}/{world.performanceTargets.mobileFps} FPS
              </div>
            </div>
            <div className="rounded-lg border border-neutral-800 bg-neutral-900 p-2.5 text-xs">
              <div className="text-neutral-400">{t.metrics.initialBudgetLabel}</div>
              <div className="mt-0.5 font-semibold text-white">
                &lt; {world.performanceTargets.initialLoadMaxMB} MB ({totalLazyRooms} {t.lazyBadge})
              </div>
            </div>
          </div>

          <h2 className="mt-4 flex items-center gap-2 text-sm font-semibold text-white">
            <Layers className="h-4 w-4 text-gold" />
            {t.roomsTitle}
          </h2>
          <div className="mt-2 grid gap-2 md:grid-cols-2">
            {rooms.map((room) => (
              <div
                key={room.id}
                className="rounded-lg border border-neutral-800 bg-neutral-900 p-3 text-xs"
              >
                <div className="flex items-center justify-between gap-2 font-semibold text-white">
                  <span>{language === 'vi' ? room.nameVi : room.nameEn}</span>
                  <span className="rounded bg-neutral-800 px-2 py-0.5 text-[10px] text-neutral-300">
                    {room.lazy ? t.lazyBadge : t.initialBadge}
                  </span>
                </div>
                <div className="mt-1 font-mono text-[10px] text-gold">{room.glbPath}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Center Reticle in 1st-Person Mouse Look */}
      {cameraMode === 'first' && pointerLocked && (
        <div className="pointer-events-none fixed left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2">
          <div className="h-2 w-2 rounded-full border border-white/80 bg-gold/80 shadow" />
        </div>
      )}

      {/* Bottom Status & Controls Hint */}
      <div className="flex flex-col items-center gap-2">
        {loadingCount > 0 && (
          <div className="inline-flex items-center gap-2 rounded-full border border-gold/40 bg-neutral-950/95 px-3 py-1 text-xs text-gold">
            <Loader2 className="h-3.5 w-3.5 animate-spin" />
            {t.hud.loadingAssets} ({loadingCount})
          </div>
        )}

        {!showMobileControls && (
          <div className="rounded-full border border-neutral-800 bg-neutral-950/95 px-4 py-1.5 text-center text-xs text-neutral-200">
            <span className="font-medium text-gold">
              {pointerLocked ? t.hud.pointerLockedActive : t.hud.pointerLockPrompt}
            </span>
            <span className="mx-2 text-neutral-600">|</span>
            <span className="text-neutral-300">{t.hud.desktopHint}</span>
          </div>
        )}
      </div>
    </div>
  );
}
