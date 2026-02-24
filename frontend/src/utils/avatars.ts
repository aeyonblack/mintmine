import AidenAvatar from '@/assets/avatars/aiden.svg'
import AlexAvatar from '@/assets/avatars/alex.svg'
import ChaseAvatar from '@/assets/avatars/chase.svg'
import ChristopherAvatar from '@/assets/avatars/christopher.svg'
import EdenAvatar from '@/assets/avatars/eden.svg'
import GeorgeAvatar from '@/assets/avatars/george.svg'
import KathyAvatar from '@/assets/avatars/kathy.svg'
import LiamAvatar from '@/assets/avatars/liam.svg'
import MasonAvatar from '@/assets/avatars/mason.svg'

// The first element is null, representing the "Initials" default fallback.
export const avatarList: (string | null)[] = [
  null,
  'aiden.svg',
  'alex.svg',
  'chase.svg',
  'christopher.svg',
  'eden.svg',
  'george.svg',
  'kathy.svg',
  'liam.svg',
  'mason.svg',
]

export const avatarMap: Record<string, string> = {
  'aiden.svg': AidenAvatar,
  'alex.svg': AlexAvatar,
  'chase.svg': ChaseAvatar,
  'christopher.svg': ChristopherAvatar,
  'eden.svg': EdenAvatar,
  'george.svg': GeorgeAvatar,
  'kathy.svg': KathyAvatar,
  'liam.svg': LiamAvatar,
  'mason.svg': MasonAvatar,
}

export function getAvatarUrl(avatarId: string | null): string | null {
  if (!avatarId) return null
  return avatarMap[avatarId] || null
}
