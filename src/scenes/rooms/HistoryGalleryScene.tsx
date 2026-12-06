import historyJson from '../../data/history.json';
import roomsJson from '../../data/rooms.json';
import type { HistoryMilestone, RoomData } from '../../types/data';
import { getRoomWorldCenter } from '../../engine/zoneDetector';
import { InteractiveExhibit } from '../InteractiveExhibit';

const milestones = (historyJson as HistoryMilestone[]).filter((item) => item.showIn3d !== false);
const room = (roomsJson as RoomData[]).find((r) => r.id === 'history-gallery');

/** Interactive History Gallery JSON exhibits placed inside `history-gallery` at Level +8.0m. */
export default function HistoryGalleryScene() {
  if (!room) return null;
  const anchor = getRoomWorldCenter(room);

  return (
    <group position={anchor} name="history-exhibits">
      {milestones.map((item) => (
        <InteractiveExhibit
          key={item.id}
          glbPath={item.glbPath}
          localPosition={item.positionMeters}
          fallbackSize={item.displayMeters}
          payload={{
            id: item.id,
            category: 'history',
            titleVi: item.titleVi,
            titleEn: item.titleEn,
            subtitleVi: `${item.year} · ${item.era}`,
            subtitleEn: `${item.year} · ${item.era}`,
            bodyVi: item.summaryVi,
            bodyEn: item.summaryEn,
            sourceUrl: item.sourceUrl,
            verify: item.verify,
          }}
        />
      ))}
    </group>
  );
}
