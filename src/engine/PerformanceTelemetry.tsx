import { useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { useTourStore } from '../stores/useTourStore';

/**
 * Lightweight zero-DOM R3F component measuring averaged WebGL frame rate (~1 Hz)
 * into `useTourStore` without triggering per-frame React re-renders.
 */
export function PerformanceTelemetry() {
  const framesRef = useRef(0);
  const elapsedRef = useRef(0);

  useFrame((_, delta) => {
    framesRef.current += 1;
    elapsedRef.current += delta;

    if (elapsedRef.current >= 1.0) {
      const measuredFps = Math.max(
        1,
        Math.round(framesRef.current / elapsedRef.current),
      );
      framesRef.current = 0;
      elapsedRef.current = 0;

      if (useTourStore.getState().fps !== measuredFps) {
        useTourStore.getState().setFps(measuredFps);
      }
    }
  });

  return null;
}
