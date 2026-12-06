import { beforeEach, describe, expect, it } from 'vitest';
import { useSettingsStore } from '../useSettingsStore';

describe('useSettingsStore (iGPU Safe defaults, Pixel Retro filter & seat LOD)', () => {
  beforeEach(() => {
    useSettingsStore.setState({
      quality: 'auto',
      pixelRetroFilter: false,
      reduceSeatDensity: true,
    });
  });

  it('defaults to iGPU-friendly auto quality and reduced seat density without pixel filter', () => {
    const state = useSettingsStore.getState();
    expect(state.quality).toBe('auto');
    expect(state.pixelRetroFilter).toBe(false);
    expect(state.reduceSeatDensity).toBe(true);
  });

  it('toggles Pixel Retro 3D filter and full vs iGPU seat density cleanly', () => {
    useSettingsStore.getState().togglePixelRetroFilter();
    expect(useSettingsStore.getState().pixelRetroFilter).toBe(true);

    useSettingsStore.getState().toggleReduceSeatDensity();
    expect(useSettingsStore.getState().reduceSeatDensity).toBe(false);

    useSettingsStore.getState().togglePixelRetroFilter();
    useSettingsStore.getState().toggleReduceSeatDensity();
    expect(useSettingsStore.getState().pixelRetroFilter).toBe(false);
    expect(useSettingsStore.getState().reduceSeatDensity).toBe(true);
  });
});
