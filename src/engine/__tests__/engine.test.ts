import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import * as THREE from 'three';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import worldJson from '../../data/world.json';
import { disposeObject3D } from '../dispose';
import { useSettingsStore } from '../../stores/useSettingsStore';
import { useTourStore } from '../../stores/useTourStore';

const rootDir = resolve(__dirname, '..', '..', '..');

describe('Phase 2 Core 3D Engine — Decoders, Disposal, Stores & 1:1m Calibration', () => {
  beforeEach(() => {
    useSettingsStore.setState({
      language: 'vi',
      cameraMode: 'first',
      quality: 'auto',
      showMobileControls: false,
      showPlaceholderDemo: false,
    });
    useTourStore.setState({
      currentRoomId: 'stadium-hub',
      playerPosition: [0, 0, 5],
      playerYaw: 0,
      pointerLocked: false,
      loadingCount: 0,
      mobileMove: { x: 0, y: 0 },
      mobileLookDelta: { x: 0, y: 0 },
    });
  });

  it('has local Draco and Basis KTX2 decoders copied into public/', () => {
    const requiredDecoders = [
      'public/draco/draco_decoder.js',
      'public/draco/draco_decoder.wasm',
      'public/draco/draco_wasm_wrapper.js',
      'public/ktx2/basis_transcoder.js',
      'public/ktx2/basis_transcoder.wasm',
    ];
    for (const rel of requiredDecoders) {
      expect(existsSync(resolve(rootDir, rel))).toBe(true);
    }
  });

  it('disposeObject3D recursively disposes geometries, materials, and texture maps', () => {
    const group = new THREE.Group();
    const geomA = new THREE.BoxGeometry(1, 1, 1);
    const texDiffuse = new THREE.Texture();
    const texNormal = new THREE.Texture();
    const matA = new THREE.MeshStandardMaterial({ map: texDiffuse, normalMap: texNormal });
    const matB = new THREE.MeshBasicMaterial();

    const spyGeom = vi.spyOn(geomA, 'dispose');
    const spyTexD = vi.spyOn(texDiffuse, 'dispose');
    const spyTexN = vi.spyOn(texNormal, 'dispose');
    const spyMatA = vi.spyOn(matA, 'dispose');
    const spyMatB = vi.spyOn(matB, 'dispose');

    group.add(new THREE.Mesh(geomA, [matA, matB]));

    expect(() => disposeObject3D(null)).not.toThrow();
    disposeObject3D(group);

    expect(spyGeom).toHaveBeenCalledTimes(1);
    expect(spyTexD).toHaveBeenCalledTimes(1);
    expect(spyTexN).toHaveBeenCalledTimes(1);
    expect(spyMatA).toHaveBeenCalledTimes(1);
    expect(spyMatB).toHaveBeenCalledTimes(1);
  });

  it('updates Zustand settings and tour state actions cleanly', () => {
    const settings = useSettingsStore.getState();
    settings.toggleLanguage();
    settings.toggleCameraMode();
    settings.setQuality('high');
    settings.togglePlaceholderDemo();
    settings.toggleMobileControls();

    const updatedSettings = useSettingsStore.getState();
    expect(updatedSettings.language).toBe('en');
    expect(updatedSettings.cameraMode).toBe('third');
    expect(updatedSettings.quality).toBe('high');
    expect(updatedSettings.showPlaceholderDemo).toBe(true);
    expect(updatedSettings.showMobileControls).toBe(true);

    const tour = useTourStore.getState();
    tour.incrementLoading();
    tour.incrementLoading();
    tour.decrementLoading();
    expect(useTourStore.getState().loadingCount).toBe(1);
    tour.decrementLoading();
    tour.decrementLoading();
    expect(useTourStore.getState().loadingCount).toBe(0);

    tour.setMobileMove(0.5, -0.75);
    expect(useTourStore.getState().mobileMove).toEqual({ x: 0.5, y: -0.75 });

    tour.addMobileLookDelta(12, -8);
    tour.addMobileLookDelta(3, 2);
    expect(tour.consumeMobileLookDelta()).toEqual({ x: 15, y: -6 });
    expect(useTourStore.getState().mobileLookDelta).toEqual({ x: 0, y: 0 });
  });

  it('verifies 1.75m player capsule passes comfortably through the 1.2m calibration doorway', () => {
    const { height, eyeHeight, radius, halfHeight } = worldJson.player;
    expect(height).toBe(1.75);
    expect(eyeHeight).toBe(1.62);
    expect(2 * halfHeight + 2 * radius).toBeCloseTo(1.75, 5);
    expect(worldJson.doorwayDefaultWidth).toBeGreaterThanOrEqual(1.2);
    expect(worldJson.doorwayDefaultWidth).toBeGreaterThan(2 * radius);
  });
});
