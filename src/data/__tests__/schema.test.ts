import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { z } from 'zod';
import {
  CirculationDataSchema,
  HistoryMilestoneSchema,
  I18nDataSchema,
  KitSchema,
  LiveFixturesSchema,
  LiveNewsSchema,
  LiveStandingsSchema,
  LockerSlotSchema,
  MunichItemSchema,
  PressHotspotSchema,
  RoomsDataSchema,
  TrophySchema,
  WorldConfigSchema,
} from '../../types/data';
import worldJson from '../world.json';
import roomsJson from '../rooms.json';
import circulationJson from '../circulation.json';
import trophiesJson from '../trophies.json';
import historyJson from '../history.json';
import munichJson from '../munich.json';
import lockersJson from '../lockers.json';
import pressJson from '../press.json';
import kitsJson from '../kits.json';
import fixturesJson from '../live/fixtures.json';
import standingsJson from '../live/standings.json';
import newsJson from '../live/news.json';
import i18nJson from '../i18n.json';

const rootDir = resolve(__dirname, '..', '..', '..');

describe('Old Trafford 3D Tour — Phase 1 Data & Invariants', () => {
  it('validates all /src/data/*.json files against Zod schemas', () => {
    expect(() => WorldConfigSchema.parse(worldJson)).not.toThrow();
    expect(() => RoomsDataSchema.parse(roomsJson)).not.toThrow();
    expect(() => CirculationDataSchema.parse(circulationJson)).not.toThrow();
    expect(() => z.array(TrophySchema).min(1).parse(trophiesJson)).not.toThrow();
    expect(() => z.array(HistoryMilestoneSchema).min(1).parse(historyJson)).not.toThrow();
    expect(() => z.array(MunichItemSchema).min(1).parse(munichJson)).not.toThrow();
    expect(() => z.array(LockerSlotSchema).min(1).parse(lockersJson)).not.toThrow();
    expect(() => z.array(PressHotspotSchema).min(1).parse(pressJson)).not.toThrow();
    expect(() => z.array(KitSchema).min(1).parse(kitsJson)).not.toThrow();
    expect(() => LiveFixturesSchema.parse(fixturesJson)).not.toThrow();
    expect(() => LiveStandingsSchema.parse(standingsJson)).not.toThrow();
    expect(() => LiveNewsSchema.parse(newsJson)).not.toThrow();
    expect(() => I18nDataSchema.parse(i18nJson)).not.toThrow();
  });

  it('enforces Rule 1: 1:1m scale, 105x68m pitch, 1.75m player, doorway width >= 1.0m', () => {
    const world = WorldConfigSchema.parse(worldJson);
    const rooms = RoomsDataSchema.parse(roomsJson);

    expect(world.unit).toBe('meter');
    expect(world.scale).toBe(1);
    expect(world.pitch.length).toBe(105);
    expect(world.pitch.width).toBe(68);
    expect(world.player.height).toBe(1.75);
    expect(Math.abs(2 * world.player.halfHeight + 2 * world.player.radius - 1.75)).toBeLessThan(1e-6);
    expect(world.doorwayMinWidth).toBeGreaterThanOrEqual(1.0);

    for (const room of rooms) {
      for (const doorway of room.doorways) {
        expect(doorway.width).toBeGreaterThanOrEqual(1.0);
        expect(doorway.height).toBeGreaterThanOrEqual(2.0);
      }
    }
  });

  it('enforces Rule 3: every glbPath uses /models/*.glb convention and is listed in ASSETS_TODO.md', () => {
    const world = WorldConfigSchema.parse(worldJson);
    const rooms = RoomsDataSchema.parse(roomsJson);
    const trophies = z.array(TrophySchema).parse(trophiesJson);
    const history = z.array(HistoryMilestoneSchema).parse(historyJson);
    const munich = z.array(MunichItemSchema).parse(munichJson);
    const lockers = z.array(LockerSlotSchema).parse(lockersJson);
    const press = z.array(PressHotspotSchema).parse(pressJson);
    const kits = z.array(KitSchema).parse(kitsJson);

    const allGlbPaths = new Set<string>([
      world.pitch.glbPath,
      world.player.avatarGlbPath,
      ...rooms.flatMap((r) => [r.glbPath, ...r.extraGlbPaths]),
      ...trophies.map((t) => t.glbPath),
      ...history.map((h) => h.glbPath),
      ...munich.map((m) => m.glbPath),
      ...lockers.map((l) => l.glbPath),
      ...press.map((p) => p.glbPath),
      ...kits.map((k) => k.glbPath),
    ]);

    const assetsTodo = readFileSync(resolve(rootDir, 'ASSETS_TODO.md'), 'utf-8');
    for (const glbPath of allGlbPaths) {
      expect(glbPath).toMatch(/^\/models\/.+\.glb$/);
      expect(assetsTodo).toContain(glbPath);
    }
  });

  it('enforces Rule 5: every factual entry includes a valid sourceUrl and boolean verify flag', () => {
    const factualCollections = [
      trophiesJson,
      historyJson,
      munichJson,
      lockersJson,
      pressJson,
      kitsJson,
    ];

    for (const items of factualCollections) {
      for (const item of items) {
        expect(() => z.string().url().parse(item.sourceUrl)).not.toThrow();
        expect(typeof item.verify).toBe('boolean');
      }
    }
  });

  it('enforces Rule 6: frontend .env.example contains zero Stripe or Football-Data API secrets', () => {
    const frontendEnvExample = readFileSync(resolve(rootDir, '.env.example'), 'utf-8');
    const activeFrontendLines = frontendEnvExample
      .split(/\r?\n/)
      .filter((line) => line.trim() !== '' && !line.trim().startsWith('#'))
      .join('\n');

    expect(activeFrontendLines).not.toMatch(
      /STRIPE_SECRET_KEY|WEBHOOK_SECRET|FOOTBALL_DATA_API_KEY|sk_live_|sk_test_|whsec_/
    );
  });

  it('enforces Rule 8: initial hub estimated payload stays under 15 MB', () => {
    const world = WorldConfigSchema.parse(worldJson);
    const rooms = RoomsDataSchema.parse(roomsJson);
    const initialHubMB = rooms.filter((r) => !r.lazy).reduce((sum, r) => sum + r.estimatedMB, 0);

    expect(initialHubMB).toBeLessThan(world.performanceTargets.initialLoadMaxMB);
  });
});
