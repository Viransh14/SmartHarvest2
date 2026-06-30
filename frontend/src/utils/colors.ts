// Hex -> [r,g,b,a] for Deck.gl RGBA color arrays.
export function hexToRgba(hex: string, alpha = 200): [number, number, number, number] {
  const h = hex.replace("#", "");
  const r = parseInt(h.substring(0, 2), 16);
  const g = parseInt(h.substring(2, 4), 16);
  const b = parseInt(h.substring(4, 6), 16);
  return [r, g, b, alpha];
}

// Map a confidence (0-100) to an alpha so low-confidence polygons render fainter.
export function confidenceAlpha(confidence: number | null | undefined): number {
  if (confidence == null) return 180;
  return Math.round(80 + (confidence / 100) * 150); // 80..230
}
