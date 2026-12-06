/**
 * Resolves static public asset paths (`/models/...`, `/draco/`, `/ktx2/`) against Vite's BASE_URL
 * so GitHub Pages subpath deployments (`/<repo>/`) never 404.
 */
export function assetUrl(
  relPath: string,
  baseUrl: string = (typeof import.meta !== 'undefined' && import.meta.env?.BASE_URL) || '/',
): string {
  if (/^https?:\/\//i.test(relPath)) return relPath;
  const normalizedBase = baseUrl.endsWith('/') ? baseUrl : `${baseUrl}/`;
  const cleanRel = relPath.replace(/^\/+/, '');
  return `${normalizedBase}${cleanRel}`;
}
