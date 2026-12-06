interface SpriteProps {
  className?: string;
}

/** Crisp 16x16 pixel-art stadium emblem (no copyrighted club crests). */
export function PixelStadiumIcon({ className = 'h-6 w-6' }: SpriteProps) {
  return (
    <svg
      viewBox="0 0 16 16"
      fill="none"
      aria-hidden="true"
      className={`pixel-art-svg ${className}`}
    >
      <rect x="2" y="3" width="12" height="2" fill="#D4AF37" />
      <rect x="1" y="5" width="14" height="7" fill="#DA291C" />
      <rect x="3" y="6" width="10" height="5" fill="#1C2233" />
      <rect x="4" y="7" width="8" height="3" fill="#2D8A4E" />
      <rect x="7" y="7" width="2" height="3" fill="#F4ECD8" opacity="0.7" />
      <rect x="2" y="12" width="12" height="2" fill="#9CA3AF" />
    </svg>
  );
}

/** Crisp 16x16 pixel-art matchday kit/calendar icon. */
export function PixelMatchdayIcon({ className = 'h-6 w-6' }: SpriteProps) {
  return (
    <svg
      viewBox="0 0 16 16"
      fill="none"
      aria-hidden="true"
      className={`pixel-art-svg ${className}`}
    >
      <rect x="3" y="2" width="3" height="2" fill="#F4ECD8" />
      <rect x="10" y="2" width="3" height="2" fill="#F4ECD8" />
      <rect x="2" y="4" width="12" height="10" fill="#DA291C" />
      <rect x="6" y="4" width="4" height="2" fill="#0B0D12" />
      <rect x="5" y="7" width="6" height="5" fill="#F4ECD8" />
      <rect x="7" y="8" width="2" height="3" fill="#DA291C" />
    </svg>
  );
}

/** Crisp 16x16 pixel-art chronicle book/clock icon for 1878+ club history. */
export function PixelHistoryIcon({ className = 'h-6 w-6' }: SpriteProps) {
  return (
    <svg
      viewBox="0 0 16 16"
      fill="none"
      aria-hidden="true"
      className={`pixel-art-svg ${className}`}
    >
      <rect x="4" y="1" width="8" height="2" fill="#D4AF37" />
      <rect x="3" y="3" width="10" height="10" fill="#1C2233" />
      <rect x="4" y="4" width="8" height="8" fill="#F4ECD8" />
      <rect x="7" y="5" width="2" height="4" fill="#DA291C" />
      <rect x="8" y="8" width="3" height="1" fill="#0B0D12" />
      <rect x="4" y="13" width="8" height="2" fill="#D4AF37" />
    </svg>
  );
}

/** Crisp 16x16 pixel-art golden trophy icon. */
export function PixelTrophyIcon({ className = 'h-6 w-6' }: SpriteProps) {
  return (
    <svg
      viewBox="0 0 16 16"
      fill="none"
      aria-hidden="true"
      className={`pixel-art-svg ${className}`}
    >
      <rect x="4" y="2" width="8" height="2" fill="#F6DC7A" />
      <rect x="2" y="3" width="2" height="4" fill="#D4AF37" />
      <rect x="12" y="3" width="2" height="4" fill="#D4AF37" />
      <rect x="4" y="4" width="8" height="5" fill="#D4AF37" />
      <rect x="6" y="5" width="2" height="2" fill="#FFF3B0" />
      <rect x="6" y="9" width="4" height="2" fill="#B58E24" />
      <rect x="4" y="11" width="8" height="3" fill="#DA291C" />
      <rect x="3" y="14" width="10" height="1" fill="#F4ECD8" />
    </svg>
  );
}

/** Original pixel-art Old Trafford stadium + park campus hero scene (zero external asset weight). */
export function PixelOldTraffordBanner({ className = 'w-full h-auto' }: SpriteProps) {
  return (
    <svg
      viewBox="0 0 160 72"
      fill="none"
      aria-hidden="true"
      className={`pixel-art-svg ${className}`}
    >
      {/* Night Matchday Sky & Pixel Floodlights */}
      <rect width="160" height="72" fill="#0E1320" />
      <rect x="10" y="6" width="2" height="2" fill="#F4ECD8" opacity="0.6" />
      <rect x="36" y="4" width="2" height="2" fill="#D4AF37" opacity="0.8" />
      <rect x="122" y="5" width="2" height="2" fill="#F4ECD8" opacity="0.6" />
      <rect x="144" y="8" width="2" height="2" fill="#D4AF37" opacity="0.7" />
      <rect x="26" y="12" width="18" height="3" fill="#FFF4C2" />
      <rect x="116" y="12" width="18" height="3" fill="#FFF4C2" />

      {/* Outer Stadium Roof Cantilever & Steel Trusses */}
      <rect x="20" y="18" width="120" height="5" fill="#D8DEE9" />
      <rect x="22" y="23" width="116" height="3" fill="#9CA3AF" />
      <rect x="16" y="26" width="128" height="4" fill="#DA291C" />

      {/* Facade Curtain Glass & Brick Stands */}
      <rect x="18" y="30" width="124" height="18" fill="#991B1B" />
      <rect x="24" y="32" width="112" height="10" fill="#1E293B" />
      <rect x="28" y="34" width="14" height="6" fill="#38BDF8" opacity="0.45" />
      <rect x="46" y="34" width="14" height="6" fill="#FDE68A" opacity="0.55" />
      <rect x="64" y="34" width="32" height="6" fill="#DA291C" />
      <rect x="70" y="36" width="20" height="2" fill="#F4ECD8" />
      <rect x="100" y="34" width="14" height="6" fill="#FDE68A" opacity="0.55" />
      <rect x="118" y="34" width="14" height="6" fill="#38BDF8" opacity="0.45" />

      {/* Lower Brick Wall & 1910 Tunnel Arch */}
      <rect x="20" y="44" width="120" height="8" fill="#B91C1C" />
      <rect x="74" y="44" width="12" height="8" fill="#0B0D12" />
      <rect x="73" y="43" width="14" height="2" fill="#D4AF37" />

      {/* Striped Pitch Cutaway Peek & Exterior Campus Park */}
      <rect x="0" y="52" width="160" height="20" fill="#1B4332" />
      <rect x="20" y="52" width="120" height="6" fill="#4B5563" />
      <rect x="44" y="58" width="72" height="10" fill="#2D8A4E" />
      <rect x="52" y="58" width="8" height="10" fill="#359E59" />
      <rect x="68" y="58" width="8" height="10" fill="#359E59" />
      <rect x="84" y="58" width="8" height="10" fill="#359E59" />
      <rect x="100" y="58" width="8" height="10" fill="#359E59" />

      {/* Surrounding Park Trees (00_Site_Context Preview) */}
      <rect x="6" y="48" width="8" height="8" fill="#2D8A4E" />
      <rect x="9" y="56" width="2" height="4" fill="#78350F" />
      <rect x="146" y="48" width="8" height="8" fill="#2D8A4E" />
      <rect x="149" y="56" width="2" height="4" fill="#78350F" />
      <rect x="0" y="64" width="160" height="8" fill="#0F172A" opacity="0.55" />
    </svg>
  );
}

interface JerseySpriteProps {
  primary: string;
  secondary: string;
  trim: string;
  className?: string;
}

/** Crisp 24x24 pixel-art football shirt colored dynamically from kit palette (zero crests). */
export function PixelJerseySprite({
  primary,
  secondary,
  trim,
  className = 'h-16 w-16',
}: JerseySpriteProps) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      aria-hidden="true"
      className={`pixel-art-svg ${className}`}
    >
      {/* Collar & shoulders */}
      <rect x="8" y="2" width="2" height="2" fill={secondary} />
      <rect x="14" y="2" width="2" height="2" fill={secondary} />
      <rect x="10" y="3" width="4" height="2" fill="#0B0D12" />
      <rect x="6" y="3" width="12" height="2" fill={primary} />

      {/* Sleeves */}
      <rect x="2" y="5" width="4" height="6" fill={primary} />
      <rect x="2" y="10" width="4" height="1" fill={secondary} />
      <rect x="18" y="5" width="4" height="6" fill={primary} />
      <rect x="18" y="10" width="4" height="1" fill={secondary} />

      {/* Torso */}
      <rect x="6" y="5" width="12" height="16" fill={primary} />
      {/* Heritage subtle split/stripe */}
      <rect x="11" y="5" width="2" height="16" fill={trim} opacity="0.22" />
      {/* Minimal center chevron badge */}
      <rect x="9" y="9" width="6" height="4" fill={secondary} />
      <rect x="10" y="10" width="4" height="2" fill={trim} />
      {/* Bottom hem */}
      <rect x="6" y="20" width="12" height="1" fill={secondary} />
    </svg>
  );
}

interface TrophySpriteProps {
  category?: 'domestic' | 'european' | 'global';
  className?: string;
}

/** Crisp 24x24 pixel-art trophy silhouette colored by competition tier. */
export function PixelTrophySprite({
  category = 'domestic',
  className = 'h-14 w-14',
}: TrophySpriteProps) {
  const accent =
    category === 'european' ? '#E2E8F0' : category === 'global' ? '#38BDF8' : '#D4AF37';
  const body =
    category === 'european' ? '#CBD5E1' : category === 'global' ? '#FBBF24' : '#EAB308';
  const base = category === 'global' ? '#0F172A' : '#DA291C';

  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      aria-hidden="true"
      className={`pixel-art-svg ${className}`}
    >
      {/* Handles */}
      <rect x="3" y="5" width="3" height="6" fill={accent} />
      <rect x="18" y="5" width="3" height="6" fill={accent} />
      <rect x="4" y="6" width="2" height="4" fill="#0B0D12" />
      <rect x="18" y="6" width="2" height="4" fill="#0B0D12" />

      {/* Cup bowl */}
      <rect x="6" y="3" width="12" height="2" fill="#FFFBEB" opacity="0.85" />
      <rect x="6" y="5" width="12" height="7" fill={body} />
      <rect x="8" y="6" width="3" height="4" fill="#FEF9C3" opacity="0.7" />
      <rect x="8" y="12" width="8" height="2" fill={accent} />

      {/* Stem & plinth */}
      <rect x="10" y="14" width="4" height="3" fill={body} />
      <rect x="7" y="17" width="10" height="4" fill={base} />
      <rect x="5" y="21" width="14" height="2" fill={accent} />
    </svg>
  );
}
