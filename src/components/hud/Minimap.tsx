import { useMemo, useState } from 'react';
import { ChevronDown, ChevronUp, Compass, Footprints } from 'lucide-react';
import circulationJson from '../../data/circulation.json';
import i18nJson from '../../data/i18n.json';
import roomsJson from '../../data/rooms.json';
import worldJson from '../../data/world.json';
import type { CirculationData, I18nData, RoomData, WorldConfig } from '../../types/data';
import { useSettingsStore } from '../../stores/useSettingsStore';
import { useTourStore } from '../../stores/useTourStore';

const rooms = roomsJson as RoomData[];
const circulation = circulationJson as CirculationData;
const world = worldJson as WorldConfig;
const i18n = i18nJson as I18nData;

const SVG_W = 220;
const SVG_H = 168;
const WORLD_MIN_X = -105;
const WORLD_MAX_X = 110;
const WORLD_MIN_Z = -95;
const WORLD_MAX_Z = 80;

function toSvgX(worldX: number): number {
  const norm = (worldX - WORLD_MIN_X) / (WORLD_MAX_X - WORLD_MIN_X);
  return Math.max(4, Math.min(SVG_W - 4, norm * SVG_W));
}

function toSvgY(worldZ: number): number {
  const norm = (worldZ - WORLD_MIN_Z) / (WORLD_MAX_Z - WORLD_MIN_Z);
  return Math.max(4, Math.min(SVG_H - 4, norm * SVG_H));
}

function getFloorBand(yMeters: number): string {
  if (yMeters < -0.5) return 'basement';
  if (yMeters < 2.2) return 'ground';
  if (yMeters < 6.0) return 'concourse';
  if (yMeters < 11.0) return 'museum';
  return 'hospitality';
}

/**
 * Read-only Hardcore Walk-Only Multi-Floor Stadium Radar.
 * Plots all 21 connected Old Trafford zones, stairs, active floor band, and player pose.
 */
export function Minimap() {
  const [collapsed, setCollapsed] = useState<boolean>(
    () => typeof window !== 'undefined' && window.innerWidth < 640,
  );

  const language = useSettingsStore((s) => s.language);
  const showMobileControls = useSettingsStore((s) => s.showMobileControls);

  const currentRoomId = useTourStore((s) => s.currentRoomId);
  const currentFloorMeters = useTourStore((s) => s.currentFloorMeters);
  const visitedRoomIds = useTourStore((s) => s.visitedRoomIds);
  const playerPosition = useTourStore((s) => s.playerPosition);
  const playerYaw = useTourStore((s) => s.playerYaw);

  const t = i18n[language];
  const activeRoom =
    rooms.find((r) => r.id === currentRoomId) ??
    rooms.find((r) => r.id === 'stadium-hub');

  if (!activeRoom) return null;

  const activeName = language === 'vi' ? activeRoom.nameVi : activeRoom.nameEn;
  const activeBand = getFloorBand(currentFloorMeters);
  const floorFormatted = `${currentFloorMeters >= 0 ? '+' : ''}${currentFloorMeters.toFixed(1)}m`;

  const px = toSvgX(playerPosition[0]);
  const pz = toSvgY(playerPosition[2]);
  const yawDeg = (-playerYaw * 180) / Math.PI;

  const staticRadar = useMemo(() => {
    const pX1 = toSvgX(-world.pitch.length / 2);
    const pX2 = toSvgX(world.pitch.length / 2);
    const pZ1 = toSvgY(-world.pitch.width / 2);
    const pZ2 = toSvgY(world.pitch.width / 2);
    return { pX1, pX2, pZ1, pZ2 };
  }, []);

  const pitchX1 = staticRadar.pX1;
  const pitchX2 = staticRadar.pX2;
  const pitchZ1 = staticRadar.pZ1;
  const pitchZ2 = staticRadar.pZ2;

  return (
    <aside
      onPointerDown={(e) => e.stopPropagation()}
      className={`pointer-events-auto fixed right-3 z-20 w-64 rounded-xl border border-neutral-800 bg-neutral-950/95 shadow-2xl sm:right-5 sm:w-72 ${
        showMobileControls ? 'bottom-44' : 'bottom-4'
      }`}
    >
      {/* Header Bar */}
      <button
        type="button"
        onClick={() => setCollapsed((v) => !v)}
        className="flex w-full items-center justify-between gap-2 px-3 py-2 text-left"
      >
        <div className="min-w-0">
          <div className="flex items-center justify-between gap-2 text-xs font-semibold text-gold">
            <span className="inline-flex items-center gap-1.5 truncate">
              <Compass className="h-3.5 w-3.5 shrink-0" />
              <span className="truncate">{t.minimap.title}</span>
            </span>
            <span className="shrink-0 rounded bg-neutral-900 px-1.5 py-0.5 font-mono text-[10px] text-sky-300">
              {t.minimap.floorLabel} {floorFormatted}
            </span>
          </div>
          <div className="truncate text-[11px] font-medium text-neutral-200">
            {t.minimap.currentZoneLabel}: {activeName}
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
          {/* Multi-Floor Radar Schematic */}
          <div className="relative overflow-hidden rounded-lg border border-neutral-800 bg-[#090d14]">
            <svg
              viewBox={`0 0 ${SVG_W} ${SVG_H}`}
              className="block h-36 w-full"
              role="img"
              aria-label={t.minimap.title}
            >
              {/* 105×68m Old Trafford Turf Spatial Anchor */}
              <rect
                x={pitchX1}
                y={pitchZ1}
                width={pitchX2 - pitchX1}
                height={pitchZ2 - pitchZ1}
                fill="#11341b"
                stroke="#4ade80"
                strokeOpacity={activeBand === 'ground' ? 0.55 : 0.22}
                strokeWidth={1}
                rx={2}
              />
              <line
                x1={toSvgX(0)}
                y1={pitchZ1}
                x2={toSvgX(0)}
                y2={pitchZ2}
                stroke="#4ade80"
                strokeOpacity={0.25}
                strokeWidth={0.8}
              />
              <circle
                cx={toSvgX(0)}
                cy={toSvgY(0)}
                r={8}
                fill="none"
                stroke="#4ade80"
                strokeOpacity={0.25}
                strokeWidth={0.8}
              />

              {/* Interior Rooms Highlighted by Active Floor Band */}
              {rooms
                .filter((room) => room.id !== 'stadium-hub')
                .map((room) => {
                  const x1 = toSvgX(room.worldBounds.min[0]);
                  const x2 = toSvgX(room.worldBounds.max[0]);
                  const z1 = toSvgY(room.worldBounds.min[2]);
                  const z2 = toSvgY(room.worldBounds.max[2]);
                  const sameBand = getFloorBand(room.floorLevel) === activeBand;
                  const isCurrent = room.id === activeRoom.id;
                  const isVisited = visitedRoomIds.includes(room.id);

                  return (
                    <rect
                      key={`radar-${room.id}`}
                      x={x1}
                      y={z1}
                      width={Math.max(3, x2 - x1)}
                      height={Math.max(3, z2 - z1)}
                      fill={
                        isCurrent
                          ? '#DA291C'
                          : isVisited
                            ? '#14532d'
                            : sameBand
                              ? '#1e293b'
                              : '#0f172a'
                      }
                      fillOpacity={sameBand || isCurrent ? 0.85 : 0.25}
                      stroke={isCurrent ? '#D4AF37' : sameBand ? '#94a3b8' : '#334155'}
                      strokeOpacity={sameBand || isCurrent ? 0.9 : 0.35}
                      strokeWidth={isCurrent ? 1.4 : 0.7}
                      rx={1.5}
                    />
                  );
                })}

              {/* Connecting Walkways */}
              {circulation.walkways.map((walkway) => (
                <line
                  key={`radar-${walkway.id}`}
                  x1={toSvgX(walkway.start[0])}
                  y1={toSvgY(walkway.start[2])}
                  x2={toSvgX(walkway.end[0])}
                  y2={toSvgY(walkway.end[2])}
                  stroke="#D4AF37"
                  strokeOpacity={0.45}
                  strokeWidth={1}
                />
              ))}

              {/* Staircase Symbols (▲) */}
              {circulation.staircases.map((stair) => {
                const start = stair.flights[0].start;
                const sx = toSvgX(start[0]);
                const sy = toSvgY(start[2]);
                return (
                  <polygon
                    key={`radar-${stair.id}`}
                    points={`${sx},${sy - 3} ${sx + 2.8},${sy + 2.5} ${sx - 2.8},${sy + 2.5}`}
                    fill="#38bdf8"
                    opacity={0.9}
                  />
                );
              })}

              {/* Live Player Pose Arrow */}
              <g transform={`translate(${px}, ${pz}) rotate(${yawDeg})`}>
                <polygon
                  points="0,-6.5 4.8,5 0,2.4 -4.8,5"
                  fill="#D4AF37"
                  stroke="#0B0B0D"
                  strokeWidth={0.9}
                />
              </g>
            </svg>

            <div className="flex items-center justify-between border-t border-neutral-800/80 bg-neutral-950/90 px-2 py-1 font-mono text-[10px] text-neutral-300">
              <span>
                X {playerPosition[0].toFixed(1)} · Y {playerPosition[1].toFixed(1)} · Z{' '}
                {playerPosition[2].toFixed(1)}m
              </span>
              <span className="inline-flex items-center gap-1 text-sky-300">
                ▲ {t.minimap.stairsLegend}
              </span>
            </div>
          </div>

          <div className="mt-2 flex items-center gap-1.5 text-[10px] text-neutral-400">
            <Footprints className="h-3.5 w-3.5 shrink-0 text-gold" />
            <span>{t.minimap.walkOnlyHint}</span>
          </div>
        </div>
      )}
    </aside>
  );
}
