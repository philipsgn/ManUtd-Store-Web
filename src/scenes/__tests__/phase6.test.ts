import { existsSync, openSync, readFileSync, readSync, closeSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { beforeEach, describe, expect, it } from 'vitest';
import roomsJson from '../../data/rooms.json';
import worldJson from '../../data/world.json';
import { useTourStore } from '../../stores/useTourStore';
import type { RoomData, WorldConfig } from '../../types/data';

const rooms = roomsJson as RoomData[];
const world = worldJson as WorldConfig;
const rootDir = resolve(__dirname, '..', '..', '..');

const GLTF_BINARY_MAGIC = 0x46546c67; // 'glTF' little-endian

describe('Phase 6 Performance, Asset Binary QA & Initial Payload Audit', () => {
  beforeEach(() => {
    useTourStore.setState({ fps: 60, autoDegraded: false });
  });

  it('verifies all 45/45 .glb assets in ASSETS_TODO.md exist and have valid glTF binary headers', () => {
    const assetsTodo = readFileSync(resolve(rootDir, 'ASSETS_TODO.md'), 'utf-8');
    const glbMatches = [...assetsTodo.matchAll(/`(\/models\/[^`]+\.glb)`/g)].map((m) => m[1]);
    const uniqueGlbs = [...new Set(glbMatches)];

    expect(uniqueGlbs).toHaveLength(45);

    const headerBuf = Buffer.alloc(12);
    for (const webPath of uniqueGlbs) {
      const fullPath = resolve(rootDir, 'public', webPath.replace(/^\/+/, ''));
      expect(existsSync(fullPath), `Missing .glb binary: ${webPath}`).toBe(true);
      expect(statSync(fullPath).size).toBeGreaterThan(100);

      const fd = openSync(fullPath, 'r');
      try {
        const bytesRead = readSync(fd, headerBuf, 0, 12, 0);
        expect(bytesRead).toBe(12);
        expect(headerBuf.readUInt32LE(0), `Invalid glTF magic in ${webPath}`).toBe(
          GLTF_BINARY_MAGIC,
        );
        expect(headerBuf.readUInt32LE(4), `Expected glTF v2 in ${webPath}`).toBe(2);
      } finally {
        closeSync(fd);
      }
    }
  });

  it('keeps Hub 3D assets + decoders + avatar under 15 MB initial load ceiling', () => {
    const hub = rooms.find((r) => r.id === 'stadium-hub')!;
    const initialAssetPaths = [
      hub.glbPath,
      ...hub.extraGlbPaths,
      world.player.avatarGlbPath,
      '/draco/draco_decoder.js',
      '/draco/draco_decoder.wasm',
      '/draco/draco_wasm_wrapper.js',
      '/ktx2/basis_transcoder.js',
      '/ktx2/basis_transcoder.wasm',
    ];

    const assetBytes = initialAssetPaths.reduce((sum, rel) => {
      const abs = resolve(rootDir, 'public', rel.replace(/^\/+/, ''));
      expect(existsSync(abs)).toBe(true);
      return sum + statSync(abs).size;
    }, 0);

    const assetMB = assetBytes / (1024 * 1024);
    expect(assetMB).toBeLessThan(world.performanceTargets.initialLoadMaxMB);
    expect(assetMB).toBeLessThan(4.0);
  });

  it('tracks live FPS telemetry and adaptive PerformanceMonitor degradation state cleanly', () => {
    expect(useTourStore.getState().fps).toBe(60);
    expect(useTourStore.getState().autoDegraded).toBe(false);

    useTourStore.getState().setFps(26);
    useTourStore.getState().setAutoDegraded(true);

    expect(useTourStore.getState().fps).toBe(26);
    expect(useTourStore.getState().autoDegraded).toBe(true);

    useTourStore.getState().setFps(60);
    useTourStore.getState().setAutoDegraded(false);
    expect(useTourStore.getState().fps).toBe(60);
    expect(useTourStore.getState().autoDegraded).toBe(false);
  });
});
