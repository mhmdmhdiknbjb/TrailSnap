export const activities = [
  ['cafe', 'کافه'], ['restaurant', 'رستوران و غذا'], ['cinema', 'سینما'],
  ['games', 'بازی و سرگرمی'], ['outdoors', 'پیاده‌روی و طبیعت'],
  ['arts', 'هنر و فرهنگ'], ['sports', 'ورزش'], ['live_events', 'رویداد و اجرای زنده'],
] as const

export const moods = [
  ['relaxed_chat', 'آرام و مناسب گپ'], ['high_energy', 'پرانرژی'],
  ['open_air', 'فضای باز'], ['new_experience', 'تجربهٔ جدید'],
] as const

export type Activity = typeof activities[number][0]
export type Mood = typeof moods[number][0]

export interface PlannerProfile {
  display_name: string
  city: string
  interests: Activity[]
  favorite_activities: Activity[]
  moods: Mood[]
  avoided_activities: Activity[]
  typical_budget_toman: number | null
  completed: boolean
}

export function plannerDestination(value: string | null): string {
  if (!value?.startsWith('/') || value.startsWith('//') || /[\\\u0000-\u0020]/.test(value)) return '/dashboard'
  const url = new URL(value, window.location.origin)
  if (url.origin !== window.location.origin || !/^\/(dashboard|profile|plans|invite|invitations)(\/|$)/.test(url.pathname)) {
    return '/dashboard'
  }
  return url.pathname + url.search + url.hash
}

export function plannerFlowUrl(path: '/login' | '/complete-profile', destination: string) {
  return path + '?redirect=' + encodeURIComponent(destination)
}

export async function requestPlannerProfile(token: string, profile?: Omit<PlannerProfile, 'completed'>) {
  const response = await fetch('/api/users/me/planner-profile', {
    method: profile ? 'PUT' : 'GET',
    headers: {
      Authorization: 'Bearer ' + token,
      ...(profile && { 'Content-Type': 'application/json' }),
    },
    body: profile ? JSON.stringify(profile) : undefined,
    cache: 'no-store',
  })
  if (!response.ok) return { status: response.status, profile: null }
  const result = await response.json()
  return { status: response.status, profile: (result.code === 0 ? result.data : null) as PlannerProfile | null }
}
