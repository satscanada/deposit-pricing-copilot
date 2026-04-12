/** Format policy/rate decimals from JSON (number or string). */

export function formatPercent(value: string | number, fractionDigits = 2): string {
  const n = typeof value === 'number' ? value : Number.parseFloat(String(value))
  if (!Number.isFinite(n)) {
    return String(value)
  }
  return `${n.toFixed(fractionDigits)}%`
}

export function formatNumber(value: string | number, fractionDigits = 2): string {
  const n = typeof value === 'number' ? value : Number.parseFloat(String(value))
  if (!Number.isFinite(n)) {
    return String(value)
  }
  return n.toLocaleString(undefined, {
    minimumFractionDigits: 0,
    maximumFractionDigits: fractionDigits,
  })
}
