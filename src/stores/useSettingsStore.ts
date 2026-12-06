import { create } from 'zustand';
import type { Language } from '../types/data';

export type CameraMode = 'first' | 'third';
export type QualityLevel = 'auto' | 'high' | 'low';
export type LightingMode = 'day' | 'night';

interface SettingsState {
  language: Language;
  cameraMode: CameraMode;
  quality: QualityLevel;
  lightingMode: LightingMode;
  ambienceEnabled: boolean;
  pixelRetroFilter: boolean;
  reduceSeatDensity: boolean;
  mouseSensitivity: number;
  showMobileControls: boolean;
  showPlaceholderDemo: boolean;
  toggleLanguage: () => void;
  setLanguage: (language: Language) => void;
  setCameraMode: (cameraMode: CameraMode) => void;
  toggleCameraMode: () => void;
  setQuality: (quality: QualityLevel) => void;
  toggleLightingMode: () => void;
  toggleAmbience: () => void;
  togglePixelRetroFilter: () => void;
  toggleReduceSeatDensity: () => void;
  toggleMobileControls: () => void;
  togglePlaceholderDemo: () => void;
}

const getInitialLanguage = (): Language => {
  const envLang =
    typeof import.meta !== 'undefined' && import.meta.env
      ? import.meta.env.VITE_DEFAULT_LANG
      : undefined;
  return envLang === 'en' ? 'en' : 'vi';
};

const detectCoarsePointer = (): boolean => {
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') {
    return false;
  }
  return window.matchMedia('(pointer: coarse)').matches;
};

/** Global user settings for language, camera, render quality, iGPU Pixel Retro filter, and touch controls. */
export const useSettingsStore = create<SettingsState>((set) => ({
  language: getInitialLanguage(),
  cameraMode: 'first',
  quality: 'auto',
  lightingMode: 'day',
  ambienceEnabled: false,
  pixelRetroFilter: false,
  reduceSeatDensity: true,
  mouseSensitivity: 0.0022,
  showMobileControls: detectCoarsePointer(),
  showPlaceholderDemo: false,
  toggleLanguage: () =>
    set((state) => ({ language: state.language === 'vi' ? 'en' : 'vi' })),
  setLanguage: (language) => set({ language }),
  setCameraMode: (cameraMode) => set({ cameraMode }),
  toggleCameraMode: () =>
    set((state) => ({ cameraMode: state.cameraMode === 'first' ? 'third' : 'first' })),
  setQuality: (quality) => set({ quality }),
  toggleLightingMode: () =>
    set((state) => ({ lightingMode: state.lightingMode === 'day' ? 'night' : 'day' })),
  toggleAmbience: () =>
    set((state) => ({ ambienceEnabled: !state.ambienceEnabled })),
  togglePixelRetroFilter: () =>
    set((state) => ({ pixelRetroFilter: !state.pixelRetroFilter })),
  toggleReduceSeatDensity: () =>
    set((state) => ({ reduceSeatDensity: !state.reduceSeatDensity })),
  toggleMobileControls: () =>
    set((state) => ({ showMobileControls: !state.showMobileControls })),
  togglePlaceholderDemo: () =>
    set((state) => ({ showPlaceholderDemo: !state.showPlaceholderDemo })),
}));
