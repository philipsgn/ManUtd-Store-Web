import { useState } from 'react';
import { CheckCircle2, ChevronDown, ChevronUp, Compass, Footprints, MapPin } from 'lucide-react';
import i18nJson from '../../data/i18n.json';
import roomsJson from '../../data/rooms.json';
import type { I18nData, RoomData } from '../../types/data';
import { getRoomWorldCenter } from '../../engine/zoneDetector';
import { useSettingsStore } from '../../stores/useSettingsStore';
import { useTourStore } from '../../stores/useTourStore';

const rooms = roomsJson as RoomData[];
const i18n = i18nJson as I18nData;

function getCompassBearing(dx: number, dz: number): string {
  // +X = East, -X = West, -Z = North, +Z = South
  const angle = Math.atan2(dx, -dz);
  const dirs = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
  const idx = Math.round(angle / (Math.PI / 4));
  return dirs[(idx + 8) % 8];
}

/**
 * Hardcore Walk-Only Old Trafford Exploration Tracker:
 * displays real-time 21-zone exploration progress and compass distance to the nearest
 * connected unvisited zone — with zero teleport or shortcut buttons.
 */
export function TourGuideBar() {
  const [collapsed, setCollapsed] = useState<boolean>(
    () => typeof window !== 'undefined' && window.innerWidth < 640,
  );

  const language = useSettingsStore((s) => s.language);
  const showMobileControls = useSettingsStore((s) => s.showMobileControls);

  const currentRoomId = useTourStore((s) => s.currentRoomId);
  const currentFloorMeters = useTourStore((s) => s.currentFloorMeters);
  const visitedRoomIds = useTourStore((s) => s.visitedRoomIds);
  const playerPosition = useTourStore((s) => s.playerPosition);

  const t = i18n[language];
  const activeRoom =
    rooms.find((r) => r.id === currentRoomId) ??
    rooms.find((r) => r.id === 'stadium-hub');

  if (!activeRoom) return null;

  const activeName = language === 'vi' ? activeRoom.nameVi : activeRoom.nameEn;
  const activeDesc = language === 'vi' ? activeRoom.descriptionVi : activeRoom.descriptionEn;
  const visitedCount = visitedRoomIds.length;
  const progressPct = (visitedCount / rooms.length) * 100;

  // Find nearest unvisited room (preferring directly connected neighbors first)
  const unvisitedRooms = rooms.filter((r) => !visitedRoomIds.includes(r.id));
  const neighborCandidates = unvisitedRooms.filter((r) =>
    activeRoom.connectedRoomIds.includes(r.id),
  );
  const pool = neighborCandidates.length > 0 ? neighborCandidates : unvisitedRooms;

  let nearestTarget: {
    room: RoomData;
    distMeters: number;
    bearing: string;
    dy: number;
  } | null = null;

  for (const candidate of pool) {
    const [cx, cy, cz] = getRoomWorldCenter(candidate);
    const dx = cx - playerPosition[0];
    const dy = cy - playerPosition[1];
    const dz = cz - playerPosition[2];
    const dist = Math.hypot(dx, dy, dz);
    if (!nearestTarget || dist < nearestTarget.distMeters) {
      nearestTarget = {
        room: candidate,
        distMeters: dist,
        bearing: getCompassBearing(dx, dz),
        dy: candidate.floorLevel - currentFloorMeters,
      };
    }
  }

  return (
    <aside
      onPointerDown={(e) => e.stopPropagation()}
      className={`pointer-events-auto fixed left-3 z-20 w-64 rounded-xl border border-neutral-800 bg-neutral-950/95 shadow-2xl sm:left-5 sm:w-80 ${
        showMobileControls ? 'bottom-44' : 'bottom-4'
      }`}
    >
      <button
        type="button"
        onClick={() => setCollapsed((v) => !v)}
        className="flex w-full items-center justify-between gap-2 px-3 py-2 text-left"
      >
        <div className="min-w-0">
          <div className="flex items-center gap-1.5 text-xs font-semibold text-gold">
            <Footprints className="h-3.5 w-3.5 shrink-0 text-crimson" />
            <span className="truncate">{t.tourGuide.title}</span>
          </div>
          <div className="truncate text-[11px] font-medium text-neutral-200">
            {t.tourGuide.exploredLabel}:{' '}
            <span className="font-semibold text-gold">
              {visitedCount}/{rooms.length}
            </span>{' '}
            · {activeName}
          </div>
        </div>
        {collapsed ? (
          <ChevronUp className="h-4 w-4 shrink-0 text-neutral-400" />
        ) : (
          <ChevronDown className="h-4 w-4 shrink-0 text-neutral-400" />
        )}
      </button>

      {!collapsed && (
        <div className="border-t border-neutral-800/80 px-3 pb-3 pt-2">
          {/* Exploration Progress Bar */}
          <div className="h-1.5 w-full overflow-hidden rounded-full bg-neutral-800">
            <div
              className="h-full rounded-full bg-gradient-to-r from-crimson to-gold transition-all duration-300"
              style={{ width: `${progressPct}%` }}
            />
          </div>

          <p className="mt-2 line-clamp-2 text-[11px] leading-snug text-neutral-300">
            {activeDesc}
          </p>

          {/* Compass Waypoint Guide to Nearest Unvisited Zone */}
          {nearestTarget ? (
            <div className="mt-2.5 rounded-lg border border-neutral-800 bg-neutral-900/75 px-2.5 py-1.5 text-[11px]">
              <div className="flex items-center gap-1 text-[10px] font-medium text-neutral-400">
                <Compass className="h-3 w-3 text-gold" />
                {t.tourGuide.nearestUnvisitedLabel}
              </div>
              <div className="mt-0.5 flex items-center justify-between gap-2 font-semibold text-white">
                <span className="truncate">
                  {language === 'vi' ? nearestTarget.room.nameVi : nearestTarget.room.nameEn}
                </span>
                <span className="shrink-0 font-mono text-[10px] text-gold">
                  {Math.round(nearestTarget.distMeters)}m {nearestTarget.bearing}
                  {Math.abs(nearestTarget.dy) >= 0.8
                    ? nearestTarget.dy > 0
                      ? ` · ▲+${nearestTarget.dy.toFixed(1)}m`
                      : ` · ▼${nearestTarget.dy.toFixed(1)}m`
                    : ''}
                </span>
              </div>
            </div>
          ) : (
            <div className="mt-2.5 flex items-center gap-1.5 rounded-lg border border-emerald-700/50 bg-emerald-950/40 px-2.5 py-1.5 text-[11px] font-medium text-emerald-300">
              <CheckCircle2 className="h-3.5 w-3.5 shrink-0" />
              <span>{t.tourGuide.allExploredLabel}</span>
            </div>
          )}

          {/* Read-only 21-Zone Visited Badges */}
          <div className="mt-2 flex max-h-20 flex-wrap gap-1 overflow-y-auto pr-0.5">
            {rooms.map((room) => {
              const visited = visitedRoomIds.includes(room.id);
              const isCurrent = room.id === activeRoom.id;
              const name = language === 'vi' ? room.nameVi : room.nameEn;
              return (
                <span
                  key={room.id}
                  className={`inline-flex items-center gap-1 rounded px-1.5 py-0.5 text-[9px] font-medium ${
                    isCurrent
                      ? 'border border-gold bg-crimson/35 text-gold'
                      : visited
                        ? 'border border-emerald-700/50 bg-emerald-950/40 text-emerald-300'
                        : 'border border-neutral-800 bg-neutral-900/60 text-neutral-400'
                  }`}
                >
                  {isCurrent && <MapPin className="h-2.5 w-2.5 shrink-0" />}
                  {name}
                </span>
              );
            })}
          </div>
        </div>
      )}
    </aside>
  );
}
