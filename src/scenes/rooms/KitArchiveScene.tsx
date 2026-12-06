import kitsJson from '../../data/kits.json';
import roomsJson from '../../data/rooms.json';
import i18nJson from '../../data/i18n.json';
import type { I18nData, KitData, RoomData } from '../../types/data';
import { getRoomWorldCenter } from '../../engine/zoneDetector';
import { InteractiveExhibit } from '../InteractiveExhibit';

const kits = (kitsJson as KitData[]).filter((kit) => kit.showIn3d !== false);
const i18n = i18nJson as I18nData;
const room = (roomsJson as RoomData[]).find((r) => r.id === 'megastore');

/** Non-commercial Historical Kit Archive 3D gallery anchored in the East Stand hall. */
export default function KitArchiveScene() {
  if (!room) return null;
  const anchor = getRoomWorldCenter(room);

  return (
    <group position={anchor} name="kit-archive-exhibits">
      {kits.map((kit) => (
        <InteractiveExhibit
          key={kit.id}
          glbPath={kit.glbPath}
          localPosition={kit.positionMeters}
          fallbackSize={kit.placeholderDimensions}
          payload={{
            id: kit.id,
            category: 'kit',
            titleVi: kit.nameVi,
            titleEn: kit.nameEn,
            subtitleVi: `${i18n.vi.kitArchive.seasonLabel}: ${kit.season} · ${kit.eraLabel}`,
            subtitleEn: `${i18n.en.kitArchive.seasonLabel}: ${kit.season} · ${kit.eraLabel}`,
            bodyVi: kit.designerNoteVi,
            bodyEn: kit.designerNoteEn,
            extraVi: i18n.vi.kitArchive.nonCommercialBadge,
            extraEn: i18n.en.kitArchive.nonCommercialBadge,
            sourceUrl: kit.sourceUrl,
            verify: kit.verify,
          }}
        />
      ))}
    </group>
  );
}
