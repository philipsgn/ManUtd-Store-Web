import { existsSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { beforeEach, describe, expect, it } from 'vitest';
import circulationJson from '../../data/circulation.json';
import roomsJson from '../../data/rooms.json';
import worldJson from '../../data/world.json';
import { detectZoneAtPosition } from '../../engine/zoneDetector';
import { useSettingsStore } from '../../stores/useSettingsStore';
import { useTourStore } from '../../stores/useTourStore';
import type { CirculationData, RoomData, WorldConfig } from '../../types/data';

const rooms = roomsJson as RoomData[];
const circulation = circulationJson as CirculationData;
const world = worldJson as WorldConfig;
const rootDir = resolve(__dirname, '..', '..', '..');

function publicAssetSizeBytes(webPath: string): number {
  const fullPath = resolve(rootDir, 'public', webPath.replace(/^\/+/, ''));
  expect(existsSync(fullPath), `Missing public asset: ${webPath}`).toBe(true);
  return statSync(fullPath).size;
}

describe('Phase 3 Unified 21-Zone Connected Old Trafford World (Hardcore Walk-Only)', () => {
  beforeEach(() => {
    useSettingsStore.setState({
      lightingMode: 'day',
    });
    useTourStore.setState({
      currentRoomId: 'stadium-hub',
      currentFloorMeters: 0,
      visitedRoomIds: ['stadium-hub'],
      playerPosition: [0, 0, 10],
      playerYaw: 0,
      pointerLocked: false,
      loadingCount: 0,
      mobileMove: { x: 0, y: 0 },
      mobileLookDelta: { x: 0, y: 0 },
    });
  });

  it('keeps initial Hub .glb + decoders comfortably under 15 MB and verifies all 21 zone .glbs exist', () => {
    const hub = rooms.find((room) => room.id === 'stadium-hub');
    expect(hub).toBeDefined();
    expect(hub?.lazy).toBe(false);
    expect(hub?.extraGlbPaths).toContain('/models/stadium/00_site_context.glb');

    const hubAssets = [hub!.glbPath, ...hub!.extraGlbPaths];
    const decoderAssets = [
      '/draco/draco_decoder.js',
      '/draco/draco_decoder.wasm',
      '/draco/draco_wasm_wrapper.js',
      '/ktx2/basis_transcoder.js',
      '/ktx2/basis_transcoder.wasm',
    ];

    const totalBytes = [...hubAssets, ...decoderAssets].reduce(
      (sum, assetPath) => sum + publicAssetSizeBytes(assetPath),
      0,
    );
    const totalMB = totalBytes / (1024 * 1024);
    expect(totalMB).toBeLessThan(world.performanceTargets.initialLoadMaxMB);

    for (const room of rooms) {
      expect(publicAssetSizeBytes(room.glbPath)).toBeGreaterThan(0);
    }
  });

  it('forms a single connected 21-zone walkable graph via walkways and staircases (BFS)', () => {
    expect(rooms).toHaveLength(21);

    const adj = new Map<string, Set<string>>();
    for (const room of rooms) {
      adj.set(room.id, new Set());
    }

    const addEdge = (a: string, b: string) => {
      expect(adj.has(a), `Unknown room id in circulation: ${a}`).toBe(true);
      expect(adj.has(b), `Unknown room id in circulation: ${b}`).toBe(true);
      adj.get(a)!.add(b);
      adj.get(b)!.add(a);
    };

    for (const walkway of circulation.walkways) {
      addEdge(walkway.fromRoomId, walkway.toRoomId);
    }
    for (const staircase of circulation.staircases) {
      addEdge(staircase.fromRoomId, staircase.toRoomId);
    }

    const visited = new Set<string>(['stadium-hub']);
    const queue = ['stadium-hub'];
    while (queue.length > 0) {
      const cur = queue.shift()!;
      for (const nxt of adj.get(cur) ?? []) {
        if (!visited.has(nxt)) {
          visited.add(nxt);
          queue.push(nxt);
        }
      }
    }

    expect(visited.size).toBe(rooms.length);
  });

  it('keeps every walkway and staircase flight cleanly walkable (slope <= 32 deg, width >= 1.4m)', () => {
    const checkSegment = (
      id: string,
      start: [number, number, number],
      end: [number, number, number],
      width: number,
    ) => {
      expect(width, `Segment ${id} too narrow`).toBeGreaterThanOrEqual(1.4);
      const dx = end[0] - start[0];
      const dy = end[1] - start[1];
      const dz = end[2] - start[2];
      const horiz = Math.hypot(dx, dz);
      expect(horiz, `Vertical shaft ${id} invalid for walk-only`).toBeGreaterThan(0.5);
      const slopeDeg = Math.atan2(Math.abs(dy), horiz) * (180 / Math.PI);
      expect(slopeDeg, `Segment ${id} slope ${slopeDeg.toFixed(1)} deg too steep`).toBeLessThanOrEqual(
        32,
      );
    };

    for (const walkway of circulation.walkways) {
      checkSegment(walkway.id, walkway.start, walkway.end, walkway.width);
    }
    for (const staircase of circulation.staircases) {
      staircase.flights.forEach((flight, idx) => {
        checkSegment(`${staircase.id}#${idx}`, flight.start, flight.end, flight.width);
      });
    }
  });

  it('detects all 6 elevation levels (-2.5m to +18.0m) accurately and logs visited zones without duplicates', () => {
    expect(detectZoneAtPosition(0, 0, 10).id).toBe('stadium-hub');
    expect(detectZoneAtPosition(-55.2, -1.5, 45).id).toBe('players-tunnel');
    expect(detectZoneAtPosition(-45, -1.5, 48).id).toBe('dressing-room');
    expect(detectZoneAtPosition(54, -2.5, 52).id).toBe('basement-substation');
    expect(detectZoneAtPosition(0, 8.0, -63.5).id).toBe('trophy-room');
    expect(detectZoneAtPosition(0, 12.0, 50).id).toBe('tv-studio');
    expect(detectZoneAtPosition(-28, 14.0, -64).id).toBe('family-lounge');
    expect(detectZoneAtPosition(0, 18.0, -60).id).toBe('vip-suites');
    expect(detectZoneAtPosition(78, 0, 28).id).toBe('munich-memorial');

    const tour = useTourStore.getState();
    tour.setCurrentZone('players-tunnel', -1.5);
    tour.setCurrentZone('dressing-room', -1.5);
    tour.setCurrentZone('players-tunnel', -1.5);

    const updated = useTourStore.getState();
    expect(updated.currentRoomId).toBe('players-tunnel');
    expect(updated.currentFloorMeters).toBe(-1.5);
    expect(updated.visitedRoomIds).toEqual([
      'stadium-hub',
      'players-tunnel',
      'dressing-room',
    ]);
  });
});
