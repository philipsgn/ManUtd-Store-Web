import { create } from 'zustand';

export type HubPillar = 'stadium' | 'matchday' | 'history' | 'honours';

interface HubState {
  activePillar: HubPillar;
  is3DActive: boolean;
  setActivePillar: (pillar: HubPillar) => void;
  launch3DTour: () => void;
  exit3DTour: () => void;
}

const releasePointerLockSafely = () => {
  if (typeof document !== 'undefined' && document.pointerLockElement) {
    document.exitPointerLock?.();
  }
};

/** Global state controlling the 2D Desktop-First 4-Pillar Hub and lazy-mounted 3D mode. */
export const useHubStore = create<HubState>((set) => ({
  activePillar: 'stadium',
  is3DActive: false,
  setActivePillar: (pillar) => {
    releasePointerLockSafely();
    set({ activePillar: pillar, is3DActive: false });
  },
  launch3DTour: () => set({ activePillar: 'stadium', is3DActive: true }),
  exit3DTour: () => {
    releasePointerLockSafely();
    set({ is3DActive: false });
  },
}));
