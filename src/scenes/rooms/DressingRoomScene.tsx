import lockersJson from '../../data/lockers.json';
import roomsJson from '../../data/rooms.json';
import i18nJson from '../../data/i18n.json';
import type { I18nData, LockerSlot, RoomData } from '../../types/data';
import { getRoomWorldCenter } from '../../engine/zoneDetector';
import { InteractiveExhibit } from '../InteractiveExhibit';

const lockerSlots = lockersJson as LockerSlot[];
const i18n = i18nJson as I18nData;
const room = (roomsJson as RoomData[]).find((r) => r.id === 'dressing-room');

/** Interactive Home Dressing Room JSON exhibits placed inside `dressing-room` at Level -1.5m. */
export default function DressingRoomScene() {
  if (!room) return null;
  const anchor = getRoomWorldCenter(room);

  return (
    <group position={anchor} name="dressing-exhibits">
      {lockerSlots.map((item) => (
        <InteractiveExhibit
          key={item.id}
          glbPath={item.glbPath}
          localPosition={item.positionMeters}
          fallbackSize={item.dimensionsMeters}
          payload={{
            id: item.id,
            category: 'locker',
            titleVi: item.labelVi,
            titleEn: item.labelEn,
            subtitleVi: `${i18n.vi.inspect.seatLabel} #${item.seatNumber} · ${item.roleVi}`,
            subtitleEn: `${i18n.en.inspect.seatLabel} #${item.seatNumber} · ${item.roleEn}`,
            bodyVi: item.notesVi,
            bodyEn: item.notesEn,
            sourceUrl: item.sourceUrl,
            verify: item.verify,
          }}
        />
      ))}
    </group>
  );
}
