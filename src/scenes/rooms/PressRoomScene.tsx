import pressJson from '../../data/press.json';
import roomsJson from '../../data/rooms.json';
import i18nJson from '../../data/i18n.json';
import type { I18nData, PressHotspot, RoomData } from '../../types/data';
import { getRoomWorldCenter } from '../../engine/zoneDetector';
import { InteractiveExhibit } from '../InteractiveExhibit';

const pressHotspots = pressJson as PressHotspot[];
const i18n = i18nJson as I18nData;
const room = (roomsJson as RoomData[]).find((r) => r.id === 'press-room');

/** Interactive Press Conference Room JSON exhibits placed inside `press-room` at Level -1.2m. */
export default function PressRoomScene() {
  if (!room) return null;
  const anchor = getRoomWorldCenter(room);

  return (
    <group position={anchor} name="press-exhibits">
      {pressHotspots.map((item) => (
        <InteractiveExhibit
          key={item.id}
          glbPath={item.glbPath}
          localPosition={item.positionMeters}
          fallbackSize={item.dimensionsMeters}
          payload={{
            id: item.id,
            category: 'press',
            titleVi: item.titleVi,
            titleEn: item.titleEn,
            bodyVi: item.descriptionVi,
            bodyEn: item.descriptionEn,
            extraVi: `${i18n.vi.inspect.sampleQuestionLabel}: "${item.promptSampleVi}"`,
            extraEn: `${i18n.en.inspect.sampleQuestionLabel}: "${item.promptSampleEn}"`,
            sourceUrl: item.sourceUrl,
            verify: item.verify,
          }}
        />
      ))}
    </group>
  );
}
