/**
 * 알림 표시용 순수 함수: 이동할 곳, 타입 메타(아이콘·라벨), 서버 message 가 없을 때의 대체 문장.
 * 알림 문장은 원칙적으로 서버의 `message`(명세 §4.1 Notification)를 쓴다.
 */
import { NOTIFICATION_TYPES, getRank } from '@/utils/constants'
import { resolveBadge } from '@/components/profile/badges'

/** 축하 모달(AchievementModal)을 띄우는 알림 타입 */
export const ACHIEVEMENT_TYPES = Object.freeze(['LEVEL_UP', 'BADGE_ACQUIRED'])

const profile = (username, query) =>
  username ? { name: 'profile', params: { username }, ...(query ? { query } : {}) } : null

/**
 * 알림을 눌렀을 때 이동할 라우트. 이동할 곳이 없으면 null(숨김 처리된 글 등).
 * @param {{type:string, actor?:{username:string}|null, thread?:{id:number}|null}} notification
 * @param {string|null} [myUsername] 랭크 업·배지 알림은 내 프로필로 간다
 * @returns {import('vue-router').RouteLocationRaw | null}
 */
export function getNotificationTarget(notification, myUsername = null) {
  const n = notification ?? {}
  switch (n.type) {
    case 'FOLLOW':
      return profile(n.actor?.username)
    case 'LEVEL_UP':
      return profile(myUsername)
    case 'BADGE_ACQUIRED':
      return profile(myUsername, { tab: 'badges' })
    case 'CONTENT_HIDDEN':
      // 숨김 처리된 글은 작성자에게도 404 다(명세 §4.5).
      return null
    default:
      if (n.thread?.id) return { name: 'threadDetail', params: { id: n.thread.id } }
      return profile(n.actor?.username)
  }
}

/** @param {string} type @returns {{value:string, label:string, icon:string}} */
export function getNotificationMeta(type) {
  return NOTIFICATION_TYPES[type] ?? { value: type, label: '알림', icon: '🔔' }
}

/**
 * 서버 message 가 비어 있을 때만 쓰는 대체 문장.
 * @param {{type:string, message?:string, actor?:{username:string}|null, thread?:{title:string}|null, payload?:object}} n
 */
export function getNotificationMessage(n) {
  if (n?.message) return n.message
  const actor = n?.actor?.username ?? '누군가'
  const title = n?.thread?.title ? `'${n.thread.title}'` : '기록'
  switch (n?.type) {
    case 'FOLLOW':
      return `${actor}님이 회원님을 팔로우했어요.`
    case 'THREAD_LIKE':
      return `${actor}님이 ${title}에 공감했어요.`
    case 'THREAD_COMMENT':
      return `${actor}님이 ${title}에 댓글을 남겼어요.`
    case 'LEVEL_UP':
      return `'${getRank(n.payload?.rank).label}' 랭크가 되었어요.`
    case 'BADGE_ACQUIRED':
      return `'${resolveBadge(n.payload?.badge ?? '').name}' 배지를 얻었어요.`
    case 'CONTENT_HIDDEN':
      return '회원님의 글이 신고로 숨김 처리되었어요.'
    default:
      return '새 알림이 있어요.'
  }
}
