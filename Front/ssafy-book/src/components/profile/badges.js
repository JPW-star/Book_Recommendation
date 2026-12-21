/**
 * 배지 표시 정보. 서버의 BadgeOut `{code, name, description, icon, acquired_at}` 이 기준이고,
 * 알림 payload 처럼 code 만 있을 때는 기본 배지 표(명세 §2 gamification)로 보충한다.
 * THREAD_5 · ATTENDANCE_10 은 기존 PNG 일러스트를 쓰고, 나머지는 이모지 icon 을 쓴다.
 */
import attendance10 from '@/assets/images/badges/badge_attendance_10.png'
import thread5 from '@/assets/images/badges/badge_thread_5.png'

export const BADGE_IMAGES = Object.freeze({
  THREAD_5: thread5,
  ATTENDANCE_10: attendance10,
})

/** 기본 배지(데이터 마이그레이션으로 생성되는 것과 같은 값) */
export const DEFAULT_BADGES = Object.freeze({
  FIRST_THREAD: { name: '첫 기록', icon: '✍️', description: '첫 번째 독서 기록을 남겼어요.' },
  THREAD_5: { name: '소통의 시작', icon: '💬', description: '독서 기록을 5개 남겼어요.' },
  ATTENDANCE_10: { name: '꾸준함의 증명', icon: '📅', description: '정원에 10일 출석했어요.' },
  READ_10: { name: '열 권의 여정', icon: '📚', description: '책 10권을 끝까지 읽었어요.' },
  REVIEWER_5: { name: '별점 감별사', icon: '⭐', description: '책 5권에 별점을 남겼어요.' },
  FOLLOWER_10: { name: '작은 정원사', icon: '🌱', description: '팔로워 10명이 함께해요.' },
  COMMENT_20: { name: '수다쟁이', icon: '🗨️', description: '댓글을 20개 남겼어요.' },
})

/** @param {string} [code] @returns {string|null} PNG URL */
export function getBadgeImage(code) {
  return (code && BADGE_IMAGES[code]) || null
}

/**
 * 서버 BadgeOut 또는 badge code 를 화면용 객체로 만든다.
 * @param {string | {code:string, name?:string, description?:string, icon?:string, acquired_at?:string|null}} badgeOrCode
 * @returns {{code:string, name:string, description:string, icon:string, image:string|null, acquiredAt:string|null}}
 */
export function resolveBadge(badgeOrCode) {
  const badge = typeof badgeOrCode === 'string' ? { code: badgeOrCode } : (badgeOrCode ?? {})
  const code = badge.code ?? ''
  const fallback = DEFAULT_BADGES[code] ?? {}
  return {
    code,
    name: badge.name || fallback.name || '새 배지',
    description: badge.description || fallback.description || '',
    icon: badge.icon || fallback.icon || '🏅',
    image: getBadgeImage(code),
    acquiredAt: badge.acquired_at ?? null,
  }
}
