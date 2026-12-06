import { describe, expect, it } from 'vitest';
import { assetUrl } from '../assetUrl';

describe('assetUrl (GitHub Pages subpath asset resolution)', () => {
  it('resolves asset paths cleanly under root base "/"', () => {
    expect(assetUrl('/models/stadium/01_pitch.glb', '/')).toBe('/models/stadium/01_pitch.glb');
    expect(assetUrl('/draco/', '/')).toBe('/draco/');
  });

  it('resolves asset paths cleanly under project subpath "/manutd/" and "/manutd"', () => {
    expect(assetUrl('/models/stadium/01_pitch.glb', '/manutd/')).toBe(
      '/manutd/models/stadium/01_pitch.glb',
    );
    expect(assetUrl('/models/stadium/01_pitch.glb', '/manutd')).toBe(
      '/manutd/models/stadium/01_pitch.glb',
    );
    expect(assetUrl('/draco/', '/manutd/')).toBe('/manutd/draco/');
    expect(assetUrl('/ktx2/', '/manutd')).toBe('/manutd/ktx2/');
  });

  it('leaves absolute http/https URLs untouched', () => {
    expect(assetUrl('https://example.com/model.glb', '/manutd/')).toBe(
      'https://example.com/model.glb',
    );
  });
});
