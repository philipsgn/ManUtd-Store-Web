import { beforeEach, describe, expect, it } from 'vitest';
import { useHubStore } from '../useHubStore';

describe('useHubStore (2D Hub & Lazy 3D lifecycle)', () => {
  beforeEach(() => {
    useHubStore.setState({ activePillar: 'stadium', is3DActive: false });
  });

  it('starts on 2D stadium pillar with WebGL 3D unmounted', () => {
    const state = useHubStore.getState();
    expect(state.activePillar).toBe('stadium');
    expect(state.is3DActive).toBe(false);
  });

  it('launches 3D tour and locks activePillar to stadium', () => {
    useHubStore.getState().setActivePillar('history');
    useHubStore.getState().launch3DTour();

    const state = useHubStore.getState();
    expect(state.activePillar).toBe('stadium');
    expect(state.is3DActive).toBe(true);
  });

  it('unmounts 3D automatically when switching to another pillar or exiting 3D', () => {
    useHubStore.getState().launch3DTour();
    expect(useHubStore.getState().is3DActive).toBe(true);

    useHubStore.getState().setActivePillar('honours');
    expect(useHubStore.getState().activePillar).toBe('honours');
    expect(useHubStore.getState().is3DActive).toBe(false);

    useHubStore.getState().launch3DTour();
    useHubStore.getState().exit3DTour();
    expect(useHubStore.getState().is3DActive).toBe(false);
  });
});
