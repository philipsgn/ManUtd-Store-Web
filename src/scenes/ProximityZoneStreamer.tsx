import { Suspense, lazy, useMemo, useRef, useState, type ComponentType } from 'react';
import { useFrame } from '@react-three/fiber';
import roomsJson from '../data/rooms.json';
import type { RoomData } from '../types/data';
import { AssetModel } from '../engine/AssetModel';
import { getRoomWorldCenter } from '../engine/zoneDetector';
import { useTourStore } from '../stores/useTourStore';

const rooms = roomsJson as RoomData[];
const MAX_STREAM_RADIUS_M = 42;
const STREAM_OUT_HYSTERESIS_M = 10;
const MAX_MOUNTED_INTERIORS = 4;
const INTERIOR_LIGHT_RADIUS_M = 24;
const MAX_ACTIVE_INTERIOR_LIGHTS = 2;

const LAZY_EXHIBITS: Record<string, React.LazyExoticComponent<ComponentType>> = {
  'trophy-room': lazy(() => import('./rooms/TrophyRoomScene')),
  'history-gallery': lazy(() => import('./rooms/HistoryGalleryScene')),
  'munich-memorial': lazy(() => import('./rooms/MunichMemorialScene')),
  'dressing-room': lazy(() => import('./rooms/DressingRoomScene')),
  'press-room': lazy(() => import('./rooms/PressRoomScene')),
  megastore: lazy(() => import('./rooms/KitArchiveScene')),
};

interface InteriorEntry {
  room: RoomData;
  center: [number, number, number];
  lightY: number;
  inRadius: number;
}

/**
 * Staggered, distance-capped interior zone streamer:
 * keeps at most the nearest 4 interior `.glb` zones mounted within 42m,
 * staggers mounting (`<= 1` new zone per 0.45s tick), and disposes GPU memory beyond +10m hysteresis.
 */
export function ProximityZoneStreamer() {
  const entries = useMemo<InteriorEntry[]>(
    () =>
      rooms
        .filter((room) => room.id !== 'stadium-hub')
        .map((room) => {
          const [cx, cy, cz] = getRoomWorldCenter(room);
          const spanY = room.worldBounds.max[1] - room.worldBounds.min[1];
          return {
            room,
            center: [cx, cy, cz],
            lightY: cy + Math.max(2.2, spanY * 0.72),
            inRadius: Math.min(room.streamRadiusMeters, MAX_STREAM_RADIUS_M),
          };
        }),
    [],
  );

  const [mountedMap, setMountedMap] = useState<Record<string, boolean>>(() => {
    const [px, py, pz] = useTourStore.getState().playerPosition;
    const within = entries
      .map((entry) => ({
        id: entry.room.id,
        dist: Math.hypot(px - entry.center[0], py - entry.center[1], pz - entry.center[2]),
        inRadius: entry.inRadius,
      }))
      .filter((x) => x.dist <= x.inRadius)
      .sort((a, b) => a.dist - b.dist)
      .slice(0, MAX_MOUNTED_INTERIORS);

    const init: Record<string, boolean> = {};
    for (const item of within) {
      init[item.id] = true;
    }
    return init;
  });

  const [litIds, setLitIds] = useState<string[]>([]);
  const mountedRef = useRef(mountedMap);
  const litRef = useRef<string[]>([]);
  const accumRef = useRef(0);

  useFrame((_, delta) => {
    accumRef.current += delta;
    if (accumRef.current < 0.45) return;
    accumRef.current = 0;

    const [px, py, pz] = useTourStore.getState().playerPosition;
    const prev = mountedRef.current;

    const measured = entries.map((entry) => ({
      id: entry.room.id,
      dist: Math.hypot(px - entry.center[0], py - entry.center[1], pz - entry.center[2]),
      inRadius: entry.inRadius,
      wasMounted: Boolean(prev[entry.room.id]),
    }));

    // Keep rooms still inside hysteresis, then fill remaining slots up to MAX_MOUNTED_INTERIORS
    const kept = measured
      .filter((x) => x.wasMounted && x.dist <= x.inRadius + STREAM_OUT_HYSTERESIS_M)
      .sort((a, b) => a.dist - b.dist)
      .slice(0, MAX_MOUNTED_INTERIORS);

    const nextIds = new Set(kept.map((x) => x.id));
    if (nextIds.size < MAX_MOUNTED_INTERIORS) {
      // Stagger mounting: mount at most 1 new closest zone per tick to avoid Draco WASM spikes
      const candidate = measured
        .filter((x) => !x.wasMounted && x.dist <= x.inRadius)
        .sort((a, b) => a.dist - b.dist)[0];
      if (candidate) {
        nextIds.add(candidate.id);
      }
    }

    const next: Record<string, boolean> = {};
    let changed = false;
    for (const entry of entries) {
      const id = entry.room.id;
      const shouldMount = nextIds.has(id);
      next[id] = shouldMount;
      if (shouldMount !== Boolean(prev[id])) changed = true;
    }

    if (changed) {
      mountedRef.current = next;
      setMountedMap(next);
    }

    const nextLit = measured
      .filter((x) => nextIds.has(x.id) && x.dist <= INTERIOR_LIGHT_RADIUS_M)
      .sort((a, b) => a.dist - b.dist)
      .slice(0, MAX_ACTIVE_INTERIOR_LIGHTS)
      .map((x) => x.id);

    const litChanged =
      nextLit.length !== litRef.current.length ||
      nextLit.some((id, idx) => id !== litRef.current[idx]);

    if (litChanged) {
      litRef.current = nextLit;
      setLitIds(nextLit);
    }
  });

  return (
    <group name="proximity-zone-streamer">
      {entries.map((entry) => {
        const { room, center, lightY } = entry;
        if (!mountedMap[room.id]) return null;

        const LazyExhibits = LAZY_EXHIBITS[room.id];
        const showLight = litIds.includes(room.id);

        return (
          <group key={room.id} name={`streamed-${room.id}`}>
            {!room.integratedInStadiumShell && (
              <AssetModel
                glbPath={room.glbPath}
                position={room.worldOffset}
                fallbackSize={room.boundsMeters}
                centerAtOrigin={false}
                castShadow={false}
                receiveShadow={false}
                name={`${room.id}-shell`}
              />
            )}

            {showLight && (
              <pointLight
                position={[center[0], lightY, center[2]]}
                intensity={7.5}
                distance={28}
                decay={2}
                color="#fff1dc"
              />
            )}

            {LazyExhibits && (
              <Suspense fallback={null}>
                <LazyExhibits />
              </Suspense>
            )}
          </group>
        );
      })}
    </group>
  );
}
