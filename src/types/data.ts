import { z } from 'zod';

export const Vec3Schema = z.tuple([z.number(), z.number(), z.number()]);

export const WorldConfigSchema = z.object({
  unit: z.literal('meter'),
  scale: z.literal(1),
  pitch: z.object({
    length: z.literal(105),
    width: z.literal(68),
    glbPath: z.string().regex(/^\/models\/.+\.glb$/),
  }),
  player: z.object({
    height: z.literal(1.75),
    eyeHeight: z.number().positive().max(1.75),
    radius: z.number().positive(),
    halfHeight: z.number().positive(),
    avatarGlbPath: z.string().regex(/^\/models\/.+\.glb$/),
  }),
  doorwayMinWidth: z.number().min(1.0),
  doorwayDefaultWidth: z.number().min(1.0),
  performanceTargets: z.object({
    desktopFps: z.number().min(60),
    mobileFps: z.number().min(30),
    initialLoadMaxMB: z.number().max(15),
  }),
});

export const DoorwaySchema = z.object({
  id: z.string().min(1),
  targetRoomId: z.string().min(1),
  labelVi: z.string().min(1),
  labelEn: z.string().min(1),
  position: Vec3Schema,
  rotationY: z.number(),
  width: z.number().min(1.0),
  height: z.number().min(2.0),
});

export const RoomSchema = z.object({
  id: z.string().min(1),
  nameVi: z.string().min(1),
  nameEn: z.string().min(1),
  descriptionVi: z.string().min(1),
  descriptionEn: z.string().min(1),
  glbPath: z.string().regex(/^\/models\/.+\.glb$/),
  extraGlbPaths: z.array(z.string().regex(/^\/models\/.+\.glb$/)).default([]),
  boundsMeters: Vec3Schema,
  spawnPoint: Vec3Schema,
  estimatedMB: z.number().nonnegative(),
  lazy: z.boolean(),
  worldOffset: Vec3Schema.default([0, 0, 0]),
  floorLevel: z.number().default(0),
  worldBounds: z.object({
    min: Vec3Schema,
    max: Vec3Schema,
  }),
  streamRadiusMeters: z.number().positive().default(55),
  connectedRoomIds: z.array(z.string().min(1)).default([]),
  isCoreTourStop: z.boolean().default(false),
  integratedInStadiumShell: z.boolean().optional(),
  doorways: z.array(DoorwaySchema),
});

export const RoomsDataSchema = z.array(RoomSchema).min(21);

export const WalkwaySchema = z.object({
  id: z.string().min(1),
  fromRoomId: z.string().min(1),
  toRoomId: z.string().min(1),
  start: Vec3Schema,
  end: Vec3Schema,
  width: z.number().min(1.4),
  height: z.number().min(2.4),
  style: z.enum(['tunnel', 'concrete', 'glass', 'plaza']),
  enclosed: z.boolean().default(true),
  renderGeometry: z.boolean().optional(),
});

export const StaircaseFlightSchema = z.object({
  start: Vec3Schema,
  end: Vec3Schema,
  width: z.number().min(1.4),
});

export const StaircaseSchema = z.object({
  id: z.string().min(1),
  fromRoomId: z.string().min(1),
  toRoomId: z.string().min(1),
  labelVi: z.string().min(1),
  labelEn: z.string().min(1),
  flights: z.array(StaircaseFlightSchema).min(1),
});

export const WayfindingSignSchema = z.object({
  id: z.string().min(1),
  position: Vec3Schema,
  rotationY: z.number(),
  textVi: z.string().min(1),
  textEn: z.string().min(1),
  floorLabel: z.string().min(1),
  arrow: z.enum(['left', 'right', 'up', 'down', 'straight']),
});

export const CirculationDataSchema = z.object({
  walkways: z.array(WalkwaySchema).min(10),
  staircases: z.array(StaircaseSchema).min(5),
  signs: z.array(WayfindingSignSchema).min(10),
});

export const TrophySchema = z.object({
  id: z.string().min(1),
  titleVi: z.string().min(1),
  titleEn: z.string().min(1),
  competition: z.string().min(1),
  category: z.enum(['domestic', 'european', 'global']).optional(),
  count: z.number().int().nonnegative(),
  yearsLabel: z.string().min(1),
  summaryVi: z.string().min(1),
  summaryEn: z.string().min(1),
  sourceUrl: z.string().url(),
  verify: z.boolean(),
  showIn3d: z.boolean().optional(),
  glbPath: z.string().regex(/^\/models\/.+\.glb$/),
  plinthMeters: Vec3Schema,
  positionMeters: Vec3Schema,
});

export const HistoryMilestoneSchema = z.object({
  id: z.string().min(1),
  year: z.number().int().min(1870).max(2030),
  era: z.string().min(1),
  titleVi: z.string().min(1),
  titleEn: z.string().min(1),
  summaryVi: z.string().min(1),
  summaryEn: z.string().min(1),
  sourceUrl: z.string().url(),
  verify: z.boolean(),
  showIn3d: z.boolean().optional(),
  glbPath: z.string().regex(/^\/models\/.+\.glb$/),
  displayMeters: Vec3Schema,
  positionMeters: Vec3Schema,
});

export const MunichItemSchema = z.object({
  id: z.string().min(1),
  date: z.string().min(1),
  titleVi: z.string().min(1),
  titleEn: z.string().min(1),
  descriptionVi: z.string().min(1),
  descriptionEn: z.string().min(1),
  sourceUrl: z.string().url(),
  verify: z.boolean(),
  glbPath: z.string().regex(/^\/models\/.+\.glb$/),
  dimensionsMeters: Vec3Schema,
  positionMeters: Vec3Schema,
});

export const LockerSlotSchema = z.object({
  id: z.string().min(1),
  seatNumber: z.number().int().positive(),
  roleVi: z.string().min(1),
  roleEn: z.string().min(1),
  labelVi: z.string().min(1),
  labelEn: z.string().min(1),
  notesVi: z.string().min(1),
  notesEn: z.string().min(1),
  sourceUrl: z.string().url(),
  verify: z.boolean(),
  glbPath: z.string().regex(/^\/models\/.+\.glb$/),
  dimensionsMeters: Vec3Schema,
  positionMeters: Vec3Schema,
});

export const PressHotspotSchema = z.object({
  id: z.string().min(1),
  titleVi: z.string().min(1),
  titleEn: z.string().min(1),
  descriptionVi: z.string().min(1),
  descriptionEn: z.string().min(1),
  promptSampleVi: z.string().min(1),
  promptSampleEn: z.string().min(1),
  sourceUrl: z.string().url(),
  verify: z.boolean(),
  glbPath: z.string().regex(/^\/models\/.+\.glb$/),
  dimensionsMeters: Vec3Schema,
  positionMeters: Vec3Schema,
});

export const KitSchema = z.object({
  id: z.string().min(1),
  slug: z.string().min(1),
  season: z.string().min(1),
  kitType: z.enum(['home', 'away', 'third', 'european']),
  nameVi: z.string().min(1),
  nameEn: z.string().min(1),
  designerNoteVi: z.string().min(1),
  designerNoteEn: z.string().min(1),
  paletteColors: z.array(z.string().regex(/^#[0-9A-Fa-f]{6}$/)).min(2),
  eraLabel: z.string().min(1),
  glbPath: z.string().regex(/^\/models\/.+\.glb$/),
  placeholderDimensions: Vec3Schema,
  positionMeters: Vec3Schema,
  sourceUrl: z.string().url(),
  verify: z.boolean(),
  showIn3d: z.boolean().optional(),
});

export const FixtureItemSchema = z.object({
  id: z.string().min(1),
  utcDate: z.string().min(1),
  status: z.enum(['SCHEDULED', 'TIMED', 'FINISHED', 'IN_PLAY', 'POSTPONED']),
  competition: z.string().min(1),
  homeTeam: z.string().min(1),
  awayTeam: z.string().min(1),
  homeScore: z.number().int().nullable(),
  awayScore: z.number().int().nullable(),
  venue: z.string().min(1),
  sourceUrl: z.string().url(),
});

export const LiveFixturesSchema = z.object({
  updatedAt: z.string().min(1),
  source: z.string().min(1),
  isFallback: z.boolean(),
  verify: z.boolean(),
  items: z.array(FixtureItemSchema).min(1),
});

export const StandingRowSchema = z.object({
  position: z.number().int().positive(),
  team: z.string().min(1),
  played: z.number().int().nonnegative(),
  won: z.number().int().nonnegative(),
  draw: z.number().int().nonnegative(),
  lost: z.number().int().nonnegative(),
  goalDifference: z.number().int(),
  points: z.number().int().nonnegative(),
  isFocusClub: z.boolean().optional(),
});

export const LiveStandingsSchema = z.object({
  updatedAt: z.string().min(1),
  competition: z.string().min(1),
  season: z.string().min(1),
  source: z.string().min(1),
  sourceUrl: z.string().url(),
  isFallback: z.boolean(),
  verify: z.boolean(),
  table: z.array(StandingRowSchema).min(1),
});

export const NewsItemSchema = z.object({
  id: z.string().min(1),
  title: z.string().min(1),
  summary: z.string().min(1),
  publishedAt: z.string().min(1),
  source: z.string().min(1),
  sourceUrl: z.string().url(),
  verify: z.boolean(),
});

export const LiveNewsSchema = z.object({
  updatedAt: z.string().min(1),
  source: z.string().min(1),
  isFallback: z.boolean(),
  items: z.array(NewsItemSchema).min(1),
});

export const I18nLocaleSchema = z.object({
  siteTitle: z.string().min(1),
  fanDisclaimer: z.string().min(1),
  phaseBadge: z.string().min(1),
  phaseSummary: z.string().min(1),
  languageLabel: z.string().min(1),
  scaleTitle: z.string().min(1),
  roomsTitle: z.string().min(1),
  lazyBadge: z.string().min(1),
  initialBadge: z.string().min(1),
  verifyNotice: z.string().min(1),
  controls: z.object({
    firstPerson: z.string().min(1),
    thirdPerson: z.string().min(1),
    interact: z.string().min(1),
    kitArchive: z.string().min(1),
    backToHub: z.string().min(1),
  }),
  metrics: z.object({
    pitchLabel: z.string().min(1),
    playerHeightLabel: z.string().min(1),
    doorMinLabel: z.string().min(1),
    fpsTargetsLabel: z.string().min(1),
    initialBudgetLabel: z.string().min(1),
  }),
  hud: z.object({
    positionLabel: z.string().min(1),
    cameraModeLabel: z.string().min(1),
    qualityLabel: z.string().min(1),
    qualityAuto: z.string().min(1),
    qualityHigh: z.string().min(1),
    qualityLow: z.string().min(1),
    desktopHint: z.string().min(1),
    mobileHint: z.string().min(1),
    pointerLockPrompt: z.string().min(1),
    pointerLockedActive: z.string().min(1),
    doorwayTestLabel: z.string().min(1),
    placeholderDemoOn: z.string().min(1),
    placeholderDemoOff: z.string().min(1),
    mobilePadToggle: z.string().min(1),
    loadingAssets: z.string().min(1),
    specsToggle: z.string().min(1),
    lightingDay: z.string().min(1),
    lightingNight: z.string().min(1),
    audioOn: z.string().min(1),
    audioOff: z.string().min(1),
    fpsLabel: z.string().min(1),
    pixelFilterOn: z.string().min(1),
    pixelFilterOff: z.string().min(1),
    seatLodLight: z.string().min(1),
    seatLodFull: z.string().min(1),
  }),
  minimap: z.object({
    title: z.string().min(1),
    floorLabel: z.string().min(1),
    stairsLegend: z.string().min(1),
    walkOnlyHint: z.string().min(1),
    currentZoneLabel: z.string().min(1),
  }),
  tourGuide: z.object({
    title: z.string().min(1),
    exploredLabel: z.string().min(1),
    nearestUnvisitedLabel: z.string().min(1),
    allExploredLabel: z.string().min(1),
    elevationLabel: z.string().min(1),
  }),
  inspect: z.object({
    promptHint: z.string().min(1),
    tapButton: z.string().min(1),
    closeLabel: z.string().min(1),
    sourceLabel: z.string().min(1),
    verifyBadge: z.string().min(1),
    verifiedBadge: z.string().min(1),
    sampleQuestionLabel: z.string().min(1),
    seatLabel: z.string().min(1),
    countLabel: z.string().min(1),
  }),
  kitArchive: z.object({
    title: z.string().min(1),
    subtitle: z.string().min(1),
    seasonLabel: z.string().min(1),
    eraLabel: z.string().min(1),
    nonCommercialBadge: z.string().min(1),
    selectKitHint: z.string().min(1),
  }),
  hub: z.object({
    brandSubtitle: z.string().min(1),
    igpuBadge: z.string().min(1),
    nonCommercialTag: z.string().min(1),
    backToHub2D: z.string().min(1),
    loading3DTitle: z.string().min(1),
    loading3DSubtitle: z.string().min(1),
    launch3DBtn: z.string().min(1),
    igpuSafeNote: z.string().min(1),
    stadiumHeroTitle: z.string().min(1),
    stadiumHeroBody: z.string().min(1),
    statsPitch: z.string().min(1),
    statsZones: z.string().min(1),
    statsSeats: z.string().min(1),
    statsBundle: z.string().min(1),
    batch3ComingBadge: z.string().min(1),
    pillars: z.object({
      stadium: z.object({ label: z.string().min(1), desc: z.string().min(1) }),
      matchday: z.object({ label: z.string().min(1), desc: z.string().min(1) }),
      history: z.object({ label: z.string().min(1), desc: z.string().min(1) }),
      honours: z.object({ label: z.string().min(1), desc: z.string().min(1) }),
    }),
    previewCounts: z.object({
      kitsReady: z.string().min(1),
      historyReady: z.string().min(1),
      honoursReady: z.string().min(1),
    }),
    matchdayUI: z.object({
      fixturesTitle: z.string().min(1),
      standingsTitle: z.string().min(1),
      newsTitle: z.string().min(1),
      kitsTitle: z.string().min(1),
      updatedLabel: z.string().min(1),
      fallbackNotice: z.string().min(1),
      filterAll: z.string().min(1),
      filterHome: z.string().min(1),
      filterAway: z.string().min(1),
      filterThird: z.string().min(1),
      filterEuropean: z.string().min(1),
      colPos: z.string().min(1),
      colClub: z.string().min(1),
      colPlayed: z.string().min(1),
      colWon: z.string().min(1),
      colDraw: z.string().min(1),
      colLost: z.string().min(1),
      colGd: z.string().min(1),
      colPts: z.string().min(1),
      readMore: z.string().min(1),
      vsLabel: z.string().min(1),
    }),
    historyUI: z.object({
      timelineTitle: z.string().min(1),
      munichTitle: z.string().min(1),
      munichSubtitle: z.string().min(1),
      filterAllEras: z.string().min(1),
      milestonesCount: z.string().min(1),
    }),
    honoursUI: z.object({
      cabinetTitle: z.string().min(1),
      totalTitlesLabel: z.string().min(1),
      filterAll: z.string().min(1),
      filterDomestic: z.string().min(1),
      filterEuropean: z.string().min(1),
      filterGlobal: z.string().min(1),
      honoursBreakdown: z.string().min(1),
    }),
  }),
});

export const I18nDataSchema = z.object({
  vi: I18nLocaleSchema,
  en: I18nLocaleSchema,
});

export interface InspectPayload {
  id: string;
  category: 'trophy' | 'history' | 'munich' | 'locker' | 'press' | 'kit';
  titleVi: string;
  titleEn: string;
  subtitleVi?: string;
  subtitleEn?: string;
  bodyVi: string;
  bodyEn: string;
  extraVi?: string;
  extraEn?: string;
  sourceUrl: string;
  verify: boolean;
}

export type WorldConfig = z.infer<typeof WorldConfigSchema>;
export type DoorwayData = z.infer<typeof DoorwaySchema>;
export type RoomData = z.infer<typeof RoomSchema>;
export type WalkwayData = z.infer<typeof WalkwaySchema>;
export type StaircaseData = z.infer<typeof StaircaseSchema>;
export type WayfindingSignData = z.infer<typeof WayfindingSignSchema>;
export type CirculationData = z.infer<typeof CirculationDataSchema>;
export type TrophyData = z.infer<typeof TrophySchema>;
export type HistoryMilestone = z.infer<typeof HistoryMilestoneSchema>;
export type MunichItem = z.infer<typeof MunichItemSchema>;
export type LockerSlot = z.infer<typeof LockerSlotSchema>;
export type PressHotspot = z.infer<typeof PressHotspotSchema>;
export type KitData = z.infer<typeof KitSchema>;
export type FixtureItem = z.infer<typeof FixtureItemSchema>;
export type LiveFixturesData = z.infer<typeof LiveFixturesSchema>;
export type StandingRow = z.infer<typeof StandingRowSchema>;
export type LiveStandingsData = z.infer<typeof LiveStandingsSchema>;
export type NewsItem = z.infer<typeof NewsItemSchema>;
export type LiveNewsData = z.infer<typeof LiveNewsSchema>;
export type I18nData = z.infer<typeof I18nDataSchema>;
export type Language = keyof I18nData;
