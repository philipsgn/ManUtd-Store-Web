import i18nJson from '../../data/i18n.json';
import type { I18nData } from '../../types/data';
import { useHubStore } from '../../stores/useHubStore';
import { useSettingsStore } from '../../stores/useSettingsStore';
import { HistoryPillarView } from './HistoryPillarView';
import { HonoursPillarView } from './HonoursPillarView';
import { MatchdayPillarView } from './MatchdayPillarView';
import { PixelHubHeader } from './PixelHubHeader';
import { StadiumPillarView } from './StadiumPillarView';

const i18n = i18nJson as I18nData;

/**
 * Desktop-First 2D Pixel Art Hub root container.
 * Runs at 60 FPS with zero Three.js / Rapier WebGL allocations until 3D mode is requested.
 */
export function HubShell() {
  const language = useSettingsStore((s) => s.language);
  const activePillar = useHubStore((s) => s.activePillar);
  const t = i18n[language];

  return (
    <div className="pixel-bg-grid min-h-screen w-full pb-8 text-cream">
      <PixelHubHeader />

      <main>
        {activePillar === 'stadium' && <StadiumPillarView />}
        {activePillar === 'matchday' && <MatchdayPillarView />}
        {activePillar === 'history' && <HistoryPillarView />}
        {activePillar === 'honours' && <HonoursPillarView />}
      </main>

      <footer className="mx-auto mt-6 w-full max-w-[1280px] px-4 sm:px-6">
        <div className="pixel-panel px-4 py-3 text-center text-xs text-neutral-400">
          {t.fanDisclaimer}
        </div>
      </footer>
    </div>
  );
}
