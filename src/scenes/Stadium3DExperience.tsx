import { Suspense, useEffect } from 'react';
import { Canvas } from '@react-three/fiber';
import { AdaptiveDpr, Environment, Lightformer, PerformanceMonitor } from '@react-three/drei';
import { Physics } from '@react-three/rapier';
import * as THREE from 'three';
import { useSettingsStore } from '../stores/useSettingsStore';
import { useTourStore } from '../stores/useTourStore';
import { useStadiumAudio } from '../engine/useStadiumAudio';
import { PerformanceTelemetry } from '../engine/PerformanceTelemetry';
import { UnifiedStadiumWorld } from './UnifiedStadiumWorld';
import { MobileControls } from '../engine/MobileControls';
import { TourHUD } from '../components/hud/TourHUD';
import { Minimap } from '../components/hud/Minimap';
import { TourGuideBar } from '../components/hud/TourGuideBar';
import { InspectModal } from '../components/modals/InspectModal';

/**
 * Lazy-mounted Old Trafford 3D experience (Three.js + Rapier).
 * Unmounts cleanly to free WebGL context and VRAM whenever the visitor returns to the 2D Hub.
 */
export default function Stadium3DExperience() {
  useStadiumAudio();
  const quality = useSettingsStore((s) => s.quality);
  const pixelRetroFilter = useSettingsStore((s) => s.pixelRetroFilter);
  const autoDegraded = useTourStore((s) => s.autoDegraded);
  const setAutoDegraded = useTourStore((s) => s.setAutoDegraded);

  useEffect(() => {
    return () => {
      if (typeof document !== 'undefined' && document.pointerLockElement) {
        document.exitPointerLock?.();
      }
    };
  }, []);

  const dpr: [number, number] | number = pixelRetroFilter
    ? 0.55
    : quality === 'high'
      ? [1, 1.5]
      : quality === 'low' || autoDegraded
        ? 0.72
        : 0.85;
  const shadowsEnabled = quality === 'high' && !pixelRetroFilter;

  return (
    <main
      className={`relative h-screen w-screen overflow-hidden bg-[#0B0D12] text-neutral-100 ${
        pixelRetroFilter ? 'pixel-canvas-retro' : ''
      }`}
    >
      <Canvas
        gl={{
          antialias: !pixelRetroFilter && quality === 'high',
          powerPreference: 'high-performance',
          toneMapping: THREE.ACESFilmicToneMapping,
          toneMappingExposure: 1.0,
        }}
        shadows={shadowsEnabled}
        dpr={dpr}
        camera={{ fov: 60, near: 0.1, far: 650, position: [0, 1.62, 10] }}
      >
        <color attach="background" args={['#0d0f14']} />
        <ambientLight intensity={0.18} color="#dce6f5" />

        <AdaptiveDpr pixelated />
        <PerformanceMonitor
          onDecline={() => setAutoDegraded(true)}
          onIncline={() => setAutoDegraded(false)}
        />
        <PerformanceTelemetry />

        <Suspense fallback={null}>
          <Environment resolution={128} frames={1}>
            <Lightformer
              form="rect"
              intensity={1.4}
              color="#dce8ff"
              position={[0, 12, 0]}
              rotation={[Math.PI / 2, 0, 0]}
              scale={[30, 30, 1]}
            />
            <Lightformer
              form="rect"
              intensity={1.6}
              color="#fff1db"
              position={[12, 6, 12]}
              rotation={[0, -Math.PI / 4, 0]}
              scale={[14, 8, 1]}
            />
            <Lightformer
              form="rect"
              intensity={0.9}
              color="#c8dcff"
              position={[-12, 5, -12]}
              rotation={[0, (3 * Math.PI) / 4, 0]}
              scale={[14, 8, 1]}
            />
            <Lightformer
              form="rect"
              intensity={0.45}
              color="#1c2320"
              position={[0, -6, 0]}
              rotation={[-Math.PI / 2, 0, 0]}
              scale={[30, 30, 1]}
            />
          </Environment>

          <Physics gravity={[0, -18, 0]}>
            <UnifiedStadiumWorld />
          </Physics>
        </Suspense>
      </Canvas>

      <TourHUD />
      <TourGuideBar />
      <Minimap />
      <InspectModal />
      <MobileControls />
    </main>
  );
}
