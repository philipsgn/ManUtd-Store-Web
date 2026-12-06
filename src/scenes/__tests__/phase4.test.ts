import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { beforeEach, describe, expect, it } from 'vitest';
import historyJson from '../../data/history.json';
import lockersJson from '../../data/lockers.json';
import munichJson from '../../data/munich.json';
import pressJson from '../../data/press.json';
import trophiesJson from '../../data/trophies.json';
import { useSettingsStore } from '../../stores/useSettingsStore';
import { useTourStore } from '../../stores/useTourStore';
import type { InspectPayload } from '../../types/data';

const rootDir = resolve(__dirname, '..', '..', '..');

describe('Phase 4 Architectural Detailing & Interactive 5-Room Exhibits', () => {
  beforeEach(() => {
    useSettingsStore.setState({ ambienceEnabled: false });
    useTourStore.setState({
      nearbyExhibit: null,
      inspectedExhibit: null,
    });
  });

  it('backs all 15 3D themed exhibits plus expanded 2D archives with existing .glb files, sourceUrl citations, and verify flags', () => {
    const collections = [
      { name: 'trophies', items: trophiesJson },
      { name: 'history', items: historyJson },
      { name: 'munich', items: munichJson },
      { name: 'lockers', items: lockersJson },
      { name: 'press', items: pressJson },
    ];

    let total3d = 0;
    for (const group of collections) {
      expect(group.items.length).toBeGreaterThan(0);
      for (const item of group.items) {
        const showIn3d =
          'showIn3d' in item ? (item as { showIn3d?: boolean }).showIn3d !== false : true;
        if (showIn3d) {
          total3d += 1;
        }
        const fullGlb = resolve(rootDir, 'public', item.glbPath.replace(/^\/+/, ''));
        expect(existsSync(fullGlb), `Missing exhibit glb in ${group.name}: ${item.glbPath}`).toBe(
          true,
        );
        expect(item.sourceUrl).toMatch(/^https?:\/\//);
        expect(typeof item.verify).toBe('boolean');
      }
    }
    expect(total3d).toBe(15);
  });

  it('handles proximity exhibit registration, InspectModal open/close, and stadium ambience toggle', () => {
    const samplePayload: InspectPayload = {
      id: 'european-cup-ucl',
      category: 'trophy',
      titleVi: trophiesJson[1].titleVi,
      titleEn: trophiesJson[1].titleEn,
      subtitleVi: trophiesJson[1].competition,
      subtitleEn: trophiesJson[1].competition,
      bodyVi: trophiesJson[1].summaryVi,
      bodyEn: trophiesJson[1].summaryEn,
      sourceUrl: trophiesJson[1].sourceUrl,
      verify: trophiesJson[1].verify,
    };

    const tour = useTourStore.getState();
    tour.setNearbyExhibit(samplePayload);
    expect(useTourStore.getState().nearbyExhibit?.id).toBe('european-cup-ucl');

    tour.openInspectModal(samplePayload);
    expect(useTourStore.getState().inspectedExhibit?.id).toBe('european-cup-ucl');

    tour.closeInspectModal();
    expect(useTourStore.getState().inspectedExhibit).toBeNull();

    expect(useSettingsStore.getState().ambienceEnabled).toBe(false);
    useSettingsStore.getState().toggleAmbience();
    expect(useSettingsStore.getState().ambienceEnabled).toBe(true);
    useSettingsStore.getState().toggleAmbience();
    expect(useSettingsStore.getState().ambienceEnabled).toBe(false);
  });
});
