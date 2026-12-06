import { Suspense, lazy } from 'react';
import i18nJson from './data/i18n.json';
import type { I18nData } from './types/data';
import { HubShell } from './components/hub/HubShell';
import { useHubStore } from './stores/useHubStore';
import { useSettingsStore } from './stores/useSettingsStore';

const i18n = i18nJson as I18nData;

const Stadium3DExperience = lazy(() => import('./scenes/Stadium3DExperience'));

function PixelLoading3DScreen() {
  const language = useSettingsStore((s) => s.language);
  const exit3DTour = useHubStore((s) => s.exit3DTour);
  const t = i18n[language];

  return (
    <main className="pixel-bg-grid flex min-h-screen w-screen items-center justify-center p-6 text-cream">
      <div className="pixel-panel-gold w-full max-w-lg p-6 text-center">
        <p className="font-pixel text-sm leading-relaxed text-gold">{t.hub.loading3DTitle}</p>
        <p className="mt-3 font-mono text-xs text-neutral-300">{t.hub.loading3DSubtitle}</p>
        <button
          type="button"
          onClick={exit3DTour}
          className="pixel-btn mt-5 px-4 py-2 text-xs font-bold"
        >
          {t.hub.backToHub2D}
        </button>
      </div>
    </main>
  );
}

/**
 * Root application shell: defaults to the zero-WebGL Pixel Art 2D Hub
 * and lazy-mounts the 3D Old Trafford world only when requested.
 */
export default function App() {
  const is3DActive = useHubStore((s) => s.is3DActive);

  if (!is3DActive) {
    return <HubShell />;
  }

  return (
    <Suspense fallback={<PixelLoading3DScreen />}>
      <Stadium3DExperience />
    </Suspense>
  );
}
