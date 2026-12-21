/**
 * 알림 스토어. 읽지 않은 개수와 60초 폴링만 담당한다(목록은 화면에서 usePaginatedList 로).
 * App.vue 가 로그인 상태에 따라 start()/stop() 을 부른다.
 *
 * 개수가 어긋나지 않도록:
 * - 요청 번호(seq): 새 요청·로컬 변경·stop() 이 번호를 올린다. 응답이 올 때 번호가 바뀌었으면 버린다
 *   (늦게 온 예전 폴링이 새 값이나 로그아웃 후의 0 을 덮어쓰지 않는다).
 * - 세션 번호(epoch): stop() 이 올린다. 로그아웃 전에 시작한 읽음 처리는 끝나도 개수를 건드리지 않는다.
 * - 같은 알림을 여러 곳에서 읽음 처리해도(벨 패널 → 축하 모달) 한 번만 줄이고, 끝나면 서버 개수로 다시 맞춘다.
 */
import { ref } from 'vue'
import { defineStore } from 'pinia'

import * as notificationsApi from '@/api/notifications'
import { NOTIFICATION_POLL_MS } from '@/utils/constants'

export const useNotificationStore = defineStore('notifications', () => {
  const unreadCount = ref(0)
  const polling = ref(false)

  let timer = null
  /** 마지막으로 시작한 개수 요청(또는 로컬 변경)의 번호 */
  let seq = 0
  /** stop() 마다 바뀌는 세션 번호 */
  let epoch = 0
  /** 이번 세션에서 이미 개수를 줄인 알림 id */
  const countedIds = new Set()

  /** 진행 중인 개수 요청의 응답을 무효로 만든다. */
  function invalidate() {
    seq += 1
  }

  async function fetchUnreadCount() {
    invalidate()
    const id = seq
    try {
      const { count } = await notificationsApi.getUnreadCount()
      if (id === seq) unreadCount.value = Math.max(0, Number(count) || 0)
    } catch {
      // 폴링 실패는 조용히 무시한다(다음 주기에 다시 시도).
    }
    return unreadCount.value
  }

  function onVisibilityChange() {
    if (document.visibilityState === 'visible') fetchUnreadCount()
  }

  /** 즉시 한 번 불러오고 60초마다 갱신한다. 탭이 숨겨져 있으면 건너뛴다. */
  function start({ initialCount } = {}) {
    if (typeof initialCount === 'number') unreadCount.value = Math.max(0, initialCount)
    if (timer) return
    polling.value = true
    fetchUnreadCount()
    timer = setInterval(() => {
      if (document.visibilityState !== 'hidden') fetchUnreadCount()
    }, NOTIFICATION_POLL_MS)
    document.addEventListener('visibilitychange', onVisibilityChange)
  }

  function stop() {
    if (timer) clearInterval(timer)
    timer = null
    polling.value = false
    epoch += 1
    invalidate()
    countedIds.clear()
    unreadCount.value = 0
    document.removeEventListener('visibilitychange', onVisibilityChange)
  }

  function setUnreadCount(count) {
    invalidate()
    unreadCount.value = Math.max(0, Number(count) || 0)
  }

  /**
   * 알림 하나를 읽음 처리한다. 실패하면 reject 하고 개수는 그대로 둔다.
   * @param {number} id
   * @param {{wasUnread?:boolean}} [options]  화면에서 안 읽음이었던 알림만 개수를 줄인다.
   *   같은 id 는 세션마다 한 번만 줄인다. 끝나면 서버 개수로 다시 맞춘다.
   */
  async function markRead(id, { wasUnread = true } = {}) {
    const session = epoch
    await notificationsApi.markNotificationRead(id)
    if (session !== epoch) return
    if (wasUnread && !countedIds.has(id)) {
      countedIds.add(id)
      unreadCount.value = Math.max(0, unreadCount.value - 1)
    }
    // 그 사이에 시작된 예전 폴링 응답은 이 요청이 무효로 만든다.
    fetchUnreadCount()
  }

  async function markAllRead() {
    const session = epoch
    await notificationsApi.markAllNotificationsRead()
    if (session !== epoch) return
    unreadCount.value = 0
    fetchUnreadCount()
  }

  return {
    unreadCount,
    polling,
    start,
    stop,
    fetchUnreadCount,
    setUnreadCount,
    markRead,
    markAllRead,
  }
})
