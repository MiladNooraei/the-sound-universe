export function panelFor(path: string): string | null {
  if (path === '/artist' || path.startsWith('/artist/')) return '/artist';
  return ['/connect', '/dna', '/discover', '/about'].includes(path) ? path : null;
}
