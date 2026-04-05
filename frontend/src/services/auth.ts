import { get, patch, post } from '@/services/api/client'

export interface AppAuthUser {
  id: string
  email: string | null
  full_name: string | null
  preferred_name: string | null
  work_function: string | null
  avatar_id: string | null
  avatar_url: string | null
  favorite_subreddits: string[]
  account_status: 'active' | 'disabled' | string
  onboarding_status: 'pending' | 'completed' | string
  onboarding_step: number
  onboarding_data: Record<string, unknown>
  onboarding_completed_at: string | null
  plan_slug: 'builder' | 'pro' | null
  subscription_status: 'none' | 'active' | 'past_due' | 'cancelled' | 'expired' | string
  billing_gate_required: boolean
  created_at: string
  updated_at: string
}

interface UserWrapper {
  ok: boolean
  user: AppAuthUser
}

export interface AppAuthSession {
  id: string
  label: string
  location: string
  current: boolean
  created_at: string
  last_seen_at: string
}

export interface DeleteAccountResult {
  ok: boolean
  auth_user_deleted: boolean
  mode: 'hard_deleted' | 'disabled_local_only' | string
}

export function getAuthMe(): Promise<AppAuthUser> {
  return get<AppAuthUser>('/api/auth/me')
}

export async function updateOnboarding(payload: {
  onboarding_step?: number
  full_name?: string
  onboarding_data?: Record<string, unknown>
}): Promise<AppAuthUser> {
  const response = await patch<UserWrapper>('/api/auth/onboarding', payload)
  return response.user
}

export async function completeOnboarding(): Promise<AppAuthUser> {
  const response = await post<UserWrapper>('/api/auth/onboarding/complete', {})
  return response.user
}

export async function updateProfile(payload: {
  full_name?: string | null
  preferred_name?: string | null
  work_function?: string | null
  avatar_id?: string | null
  favorite_subreddits?: string[]
}): Promise<AppAuthUser> {
  const response = await patch<UserWrapper>('/api/auth/profile', payload)
  return response.user
}

export function listAuthSessions(): Promise<AppAuthSession[]> {
  return get<AppAuthSession[]>('/api/auth/sessions')
}

export async function deleteAccount(confirmation: string): Promise<DeleteAccountResult> {
  return post<DeleteAccountResult>('/api/auth/delete-account', { confirmation })
}
