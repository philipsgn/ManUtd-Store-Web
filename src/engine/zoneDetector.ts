import roomsJson from '../data/rooms.json';
import type { RoomData } from '../types/data';

const rooms = roomsJson as RoomData[];

/** Returns the geometric 3D center `[x, floorY, z]` of a room's worldBounds box. */
export function getRoomWorldCenter(room: RoomData): [number, number, number] {
  const { min, max } = room.worldBounds;
  return [(min[0] + max[0]) / 2, room.floorLevel, (min[2] + max[2]) / 2];
}

function getBoundsVolume(room: RoomData): number {
  const { min, max } = room.worldBounds;
  return (
    Math.max(1, max[0] - min[0]) *
    Math.max(1, max[1] - min[1]) *
    Math.max(1, max[2] - min[2])
  );
}

/**
 * Resolves which of the 21 Old Trafford zones contains the player's current 1:1m
 * foot coordinates, prioritizing the smallest matching interior room before falling
 * back to `stadium-hub`.
 */
export function detectZoneAtPosition(
  x: number,
  feetY: number,
  z: number,
): RoomData {
  let bestInterior: RoomData | null = null;
  let bestVolume = Infinity;

  for (const room of rooms) {
    if (room.id === 'stadium-hub') continue;
    const { min, max } = room.worldBounds;
    const insideXZ = x >= min[0] && x <= max[0] && z >= min[2] && z <= max[2];
    const insideY = feetY >= min[1] - 0.5 && feetY <= max[1] + 0.5;
    if (insideXZ && insideY) {
      const vol = getBoundsVolume(room);
      if (vol < bestVolume) {
        bestVolume = vol;
        bestInterior = room;
      }
    }
  }

  if (bestInterior) return bestInterior;
  return rooms.find((room) => room.id === 'stadium-hub') ?? rooms[0];
}
