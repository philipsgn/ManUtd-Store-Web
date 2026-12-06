import { create } from 'zustand';
import roomsJson from '../data/rooms.json';
import type { InspectPayload, RoomData } from '../types/data';

const rooms = roomsJson as RoomData[];

interface Vec2Delta {
  x: number;
  y: number;
}

interface TourState {
  currentRoomId: string;
  currentFloorMeters: number;
  visitedRoomIds: string[];
  playerPosition: [number, number, number];
  playerYaw: number;
  pointerLocked: boolean;
  loadingCount: number;
  mobileMove: Vec2Delta;
  mobileLookDelta: Vec2Delta;
  nearbyExhibit: InspectPayload | null;
  inspectedExhibit: InspectPayload | null;
  fps: number;
  autoDegraded: boolean;
  setCurrentRoomId: (roomId: string) => void;
  setCurrentZone: (roomId: string, floorMeters: number) => void;
  setPlayerTransform: (position: [number, number, number], yaw: number) => void;
  setPointerLocked: (locked: boolean) => void;
  incrementLoading: () => void;
  decrementLoading: () => void;
  setMobileMove: (x: number, y: number) => void;
  addMobileLookDelta: (dx: number, dy: number) => void;
  consumeMobileLookDelta: () => Vec2Delta;
  setNearbyExhibit: (item: InspectPayload | null) => void;
  openInspectModal: (item: InspectPayload) => void;
  closeInspectModal: () => void;
  setFps: (fps: number) => void;
  setAutoDegraded: (degraded: boolean) => void;
}

const initialHub = rooms.find((room) => room.id === 'stadium-hub');
const initialSpawn: [number, number, number] = initialHub
  ? [initialHub.spawnPoint[0], 0, initialHub.spawnPoint[2]]
  : [0, 0, 10];

/**
 * Live runtime tour state for the 100% connected 21-zone Old Trafford world:
 * tracks live 1:1m position, floor elevation, visited zones, touch deltas,
 * and interactive exhibit inspection modal state.
 */
export const useTourStore = create<TourState>((set, get) => ({
  currentRoomId: 'stadium-hub',
  currentFloorMeters: 0,
  visitedRoomIds: ['stadium-hub'],
  playerPosition: initialSpawn,
  playerYaw: 0,
  pointerLocked: false,
  loadingCount: 0,
  mobileMove: { x: 0, y: 0 },
  mobileLookDelta: { x: 0, y: 0 },
  nearbyExhibit: null,
  inspectedExhibit: null,
  fps: 60,
  autoDegraded: false,
  setCurrentRoomId: (currentRoomId) => set({ currentRoomId }),
  setCurrentZone: (roomId, floorMeters) =>
    set((state) => {
      const nextVisited = state.visitedRoomIds.includes(roomId)
        ? state.visitedRoomIds
        : [...state.visitedRoomIds, roomId];
      return {
        currentRoomId: roomId,
        currentFloorMeters: floorMeters,
        visitedRoomIds: nextVisited,
      };
    }),
  setPlayerTransform: (playerPosition, playerYaw) => set({ playerPosition, playerYaw }),
  setPointerLocked: (pointerLocked) => set({ pointerLocked }),
  incrementLoading: () => set((state) => ({ loadingCount: state.loadingCount + 1 })),
  decrementLoading: () =>
    set((state) => ({ loadingCount: Math.max(0, state.loadingCount - 1) })),
  setMobileMove: (x, y) => set({ mobileMove: { x, y } }),
  addMobileLookDelta: (dx, dy) =>
    set((state) => ({
      mobileLookDelta: {
        x: state.mobileLookDelta.x + dx,
        y: state.mobileLookDelta.y + dy,
      },
    })),
  consumeMobileLookDelta: () => {
    const delta = get().mobileLookDelta;
    if (delta.x !== 0 || delta.y !== 0) {
      set({ mobileLookDelta: { x: 0, y: 0 } });
    }
    return delta;
  },
  setNearbyExhibit: (nearbyExhibit) => set({ nearbyExhibit }),
  openInspectModal: (item) => {
    if (typeof document !== 'undefined' && document.pointerLockElement) {
      document.exitPointerLock();
    }
    set({ inspectedExhibit: item, pointerLocked: false });
  },
  closeInspectModal: () => set({ inspectedExhibit: null }),
  setFps: (fps) => set({ fps }),
  setAutoDegraded: (autoDegraded) => set({ autoDegraded }),
}));
