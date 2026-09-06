// Generates a deterministic "initials on colored background" avatar as an SVG
// data URI - no external service, no network call, matches the app's own
// color tokens so it never looks out of place next to real profile photos.

const PALETTE = ['#4C5FD5', '#2F9E68', '#C68A2E', '#C4483C', '#7C5CC9', '#3B8FA3']

function pickColor(seed: string): string {
  let hash = 0
  for (let i = 0; i < seed.length; i++) {
    hash = seed.charCodeAt(i) + ((hash << 5) - hash)
  }
  return PALETTE[Math.abs(hash) % PALETTE.length]
}

function getInitials(name: string | null, email: string): string {
  const source = (name && name.trim()) || email
  const parts = source.trim().split(/\s+/)
  if (parts.length >= 2) {
    return (parts[0][0] + parts[1][0]).toUpperCase()
  }
  return source.slice(0, 2).toUpperCase()
}

export function generateDefaultAvatar(name: string | null, email: string): string {
  const initials = getInitials(name, email)
  const color = pickColor(email)
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96">
    <rect width="96" height="96" rx="48" fill="${color}"/>
    <text x="48" y="48" font-family="'Space Grotesk Medium'" font-size="36" fill="white" text-anchor="middle" dominant-baseline="central">${initials}</text>
  </svg>`
  return `data:image/svg+xml;base64,${btoa(svg)}`
}