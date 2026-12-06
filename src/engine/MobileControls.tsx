import { useRef, useState } from 'react';
import { Eye } from 'lucide-react';
import i18nJson from '../data/i18n.json';
import type { I18nData } from '../types/data';
import { useSettingsStore } from '../stores/useSettingsStore';
import { useTourStore } from '../stores/useTourStore';

const i18n = i18nJson as I18nData;
const JOYSTICK_MAX_RADIUS = 42;

/**
 * Touch overlay providing a left virtual joystick for locomotion and a right drag pad for camera rotation.
 */
export function MobileControls() {
  const showMobileControls = useSettingsStore((s) => s.showMobileControls);
  const language = useSettingsStore((s) => s.language);
  const cameraMode = useSettingsStore((s) => s.cameraMode);
  const toggleCameraMode = useSettingsStore((s) => s.toggleCameraMode);

  const setMobileMove = useTourStore((s) => s.setMobileMove);
  const addMobileLookDelta = useTourStore((s) => s.addMobileLookDelta);

  const [knobOffset, setKnobOffset] = useState<{ x: number; y: number }>({ x: 0, y: 0 });
  const joyPointerId = useRef<number | null>(null);
  const joyOrigin = useRef<{ x: number; y: number }>({ x: 0, y: 0 });

  const lookPointerId = useRef<number | null>(null);
  const lookPrev = useRef<{ x: number; y: number }>({ x: 0, y: 0 });

  if (!showMobileControls) return null;

  const t = i18n[language];

  const handleJoyDown = (e: React.PointerEvent<HTMLDivElement>) => {
    e.stopPropagation();
    e.currentTarget.setPointerCapture(e.pointerId);
    const rect = e.currentTarget.getBoundingClientRect();
    joyPointerId.current = e.pointerId;
    joyOrigin.current = {
      x: rect.left + rect.width / 2,
      y: rect.top + rect.height / 2,
    };
    updateJoystick(e.clientX, e.clientY);
  };

  const updateJoystick = (clientX: number, clientY: number) => {
    const rawX = clientX - joyOrigin.current.x;
    const rawY = clientY - joyOrigin.current.y;
    const dist = Math.hypot(rawX, rawY);
    const scale = dist > JOYSTICK_MAX_RADIUS ? JOYSTICK_MAX_RADIUS / dist : 1;
    const clampedX = rawX * scale;
    const clampedY = rawY * scale;
    setKnobOffset({ x: clampedX, y: clampedY });
    setMobileMove(clampedX / JOYSTICK_MAX_RADIUS, -clampedY / JOYSTICK_MAX_RADIUS);
  };

  const handleJoyMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (joyPointerId.current !== e.pointerId) return;
    e.stopPropagation();
    updateJoystick(e.clientX, e.clientY);
  };

  const handleJoyEnd = (e: React.PointerEvent<HTMLDivElement>) => {
    if (joyPointerId.current !== e.pointerId) return;
    e.stopPropagation();
    joyPointerId.current = null;
    setKnobOffset({ x: 0, y: 0 });
    setMobileMove(0, 0);
  };

  const handleLookDown = (e: React.PointerEvent<HTMLDivElement>) => {
    e.stopPropagation();
    e.currentTarget.setPointerCapture(e.pointerId);
    lookPointerId.current = e.pointerId;
    lookPrev.current = { x: e.clientX, y: e.clientY };
  };

  const handleLookMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (lookPointerId.current !== e.pointerId) return;
    e.stopPropagation();
    const dx = e.clientX - lookPrev.current.x;
    const dy = e.clientY - lookPrev.current.y;
    lookPrev.current = { x: e.clientX, y: e.clientY };
    addMobileLookDelta(dx, dy);
  };

  const handleLookEnd = (e: React.PointerEvent<HTMLDivElement>) => {
    if (lookPointerId.current !== e.pointerId) return;
    e.stopPropagation();
    lookPointerId.current = null;
  };

  return (
    <div className="pointer-events-none fixed inset-x-0 bottom-4 z-30 flex items-end justify-between px-5 sm:px-8">
      {/* Left Virtual Movement Stick */}
      <div
        role="slider"
        aria-label={t.hud.mobileHint}
        aria-valuemin={-1}
        aria-valuemax={1}
        aria-valuenow={Math.round(knobOffset.y)}
        tabIndex={0}
        onPointerDown={handleJoyDown}
        onPointerMove={handleJoyMove}
        onPointerUp={handleJoyEnd}
        onPointerCancel={handleJoyEnd}
        className="pointer-events-auto relative flex h-28 w-28 touch-none select-none items-center justify-center rounded-full border-2 border-gold/50 bg-neutral-950/85"
      >
        <div
          style={{
            transform: `translate3d(${knobOffset.x}px, ${knobOffset.y}px, 0)`,
          }}
          className="h-11 w-11 rounded-full border border-gold bg-crimson/80 shadow-lg transition-transform duration-75"
        />
      </div>

      {/* Right Camera Look Drag Pad + Camera Mode Switch */}
      <div className="flex flex-col items-end gap-2">
        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            toggleCameraMode();
          }}
          className="pointer-events-auto inline-flex items-center gap-1.5 rounded-full border border-gold/50 bg-neutral-950/95 px-3 py-1.5 text-xs font-medium text-gold"
        >
          <Eye className="h-3.5 w-3.5" />
          {cameraMode === 'first' ? t.controls.firstPerson : t.controls.thirdPerson}
        </button>

        <div
          onPointerDown={handleLookDown}
          onPointerMove={handleLookMove}
          onPointerUp={handleLookEnd}
          onPointerCancel={handleLookEnd}
          className="pointer-events-auto flex h-28 w-28 touch-none select-none items-center justify-center rounded-full border-2 border-neutral-600/70 bg-neutral-950/85 text-center text-[10px] font-medium text-neutral-300"
        >
          {t.hud.cameraModeLabel}
        </div>
      </div>
    </div>
  );
}
