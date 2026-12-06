import munichJson from '../../data/munich.json';
import roomsJson from '../../data/rooms.json';
import type { MunichItem, RoomData } from '../../types/data';
import { getRoomWorldCenter } from '../../engine/zoneDetector';
import { InteractiveExhibit } from '../InteractiveExhibit';

const munichItems = munichJson as MunichItem[];
const room = (roomsJson as RoomData[]).find((r) => r.id === 'munich-memorial');

/** Interactive Munich Memorial JSON exhibits placed inside `munich-memorial` at East Plaza Level 0.0m. */
export default function MunichMemorialScene() {
  if (!room) return null;
  const anchor = getRoomWorldCenter(room);

  return (
    <group position={anchor} name="munich-exhibits">
      {munichItems.map((item) => (
        <InteractiveExhibit
          key={item.id}
          glbPath={item.glbPath}
          localPosition={item.positionMeters}
          fallbackSize={item.dimensionsMeters}
          payload={{
            id: item.id,
            category: 'munich',
            titleVi: item.titleVi,
            titleEn: item.titleEn,
            subtitleVi: item.date,
            subtitleEn: item.date,
            bodyVi: item.descriptionVi,
            bodyEn: item.descriptionEn,
            sourceUrl: item.sourceUrl,
            verify: item.verify,
          }}
        />
      ))}
    </group>
  );
}
