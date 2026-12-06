import trophiesJson from '../../data/trophies.json';
import roomsJson from '../../data/rooms.json';
import i18nJson from '../../data/i18n.json';
import type { I18nData, RoomData, TrophyData } from '../../types/data';
import { getRoomWorldCenter } from '../../engine/zoneDetector';
import { InteractiveExhibit } from '../InteractiveExhibit';

const trophies = (trophiesJson as TrophyData[]).filter((item) => item.showIn3d !== false);
const i18n = i18nJson as I18nData;
const room = (roomsJson as RoomData[]).find((r) => r.id === 'trophy-room');

/** Interactive Trophy Room JSON exhibits placed cleanly inside `trophy-room` at Level +8.0m. */
export default function TrophyRoomScene() {
  if (!room) return null;
  const anchor = getRoomWorldCenter(room);

  return (
    <group position={anchor} name="trophy-exhibits">
      {trophies.map((item) => (
        <InteractiveExhibit
          key={item.id}
          glbPath={item.glbPath}
          localPosition={item.positionMeters}
          fallbackSize={item.plinthMeters}
          payload={{
            id: item.id,
            category: 'trophy',
            titleVi: item.titleVi,
            titleEn: item.titleEn,
            subtitleVi: `${item.competition} · ${i18n.vi.inspect.countLabel}: ${item.count}`,
            subtitleEn: `${item.competition} · ${i18n.en.inspect.countLabel}: ${item.count}`,
            bodyVi: item.summaryVi,
            bodyEn: item.summaryEn,
            extraVi: item.yearsLabel,
            extraEn: item.yearsLabel,
            sourceUrl: item.sourceUrl,
            verify: item.verify,
          }}
        />
      ))}
    </group>
  );
}
