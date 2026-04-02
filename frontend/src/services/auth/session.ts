import type { Session } from '@supabase/supabase-js'

interface SessionSnapshot {
  accessToken: string | null
  expiresAtMs: number | null
}

let snapshot: SessionSnapshot = {
  accessToken: null,
  expiresAtMs: null,
}

export function setSessionSnapshot(session: Session | null): void {
  snapshot = {
    accessToken: session?.access_token ?? null,
    expiresAtMs: session?.expires_at ? session.expires_at * 1000 : null,
  }
}

export function getSessionSnapshot(): SessionSnapshot {
  return snapshot
}
