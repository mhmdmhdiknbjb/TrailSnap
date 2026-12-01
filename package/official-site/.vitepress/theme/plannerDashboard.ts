import { plannerDestination, plannerFlowUrl, requestPlannerProfile } from './plannerProfile'

export interface Group {
  id: string
  name: string
  member_count: number
}

export interface PublicAccount {
  username: string
  display_name: string
}

export interface Invitation {
  group_id: string
  group_name: string
  sender_name: string
}

export interface Plan {
  id: string
  group_id: string
  group_name: string
  title: string
  status: string
  scheduled_at: string | null
}

export interface Dashboard {
  me: PublicAccount
  groups: Group[]
  invitations: Invitation[]
  plans: Plan[]
}

export class PlannerRequestError extends Error {
  constructor(readonly status: number) {
    super('Planner request failed')
  }
}

function currentDestination() {
  return plannerDestination(location.pathname + location.search + location.hash)
}

export function goToPlannerLogin() {
  localStorage.removeItem('user_token')
  location.replace(plannerFlowUrl('/login', currentDestination()))
}

export async function requirePlannerProfile() {
  const token = localStorage.getItem('user_token')
  if (!token) {
    goToPlannerLogin()
    return false
  }
  const { status, profile } = await requestPlannerProfile(token)
  if (status === 401 || status === 403) {
    goToPlannerLogin()
    return false
  }
  if (!profile) throw new PlannerRequestError(status)
  if (!profile.completed) {
    location.replace(plannerFlowUrl('/complete-profile', currentDestination()))
    return false
  }
  return true
}

export async function plannerRequest<T>(path: string, method: 'GET' | 'POST' = 'GET', body?: object, authenticated = true) {
  const token = authenticated ? localStorage.getItem('user_token') : null
  const response = await fetch('/api/planner' + path, {
    method,
    cache: 'no-store',
    headers: {
      ...(token && { Authorization: 'Bearer ' + token }),
      ...(body && { 'Content-Type': 'application/json' }),
    },
    body: body && JSON.stringify(body),
  })
  if (authenticated && (response.status === 401 || response.status === 403)) goToPlannerLogin()
  if (!response.ok) throw new PlannerRequestError(response.status)
  const result = await response.json()
  if (result.code !== 0 || result.data == null) throw new PlannerRequestError(response.status)
  return result.data as T
}

export function planStartUrl(group: Group) {
  return '/plans/new?group=' + encodeURIComponent(group.id)
}

export function planDetailUrl(plan: Plan) {
  return '/plans/detail?id=' + encodeURIComponent(plan.id)
}

export function planStatus(status: string) {
  return status === 'draft' ? 'پیش‌نویس' : status
}

export function planDate(date: string) {
  return new Intl.DateTimeFormat('fa-IR', { dateStyle: 'long' }).format(new Date(date))
}
