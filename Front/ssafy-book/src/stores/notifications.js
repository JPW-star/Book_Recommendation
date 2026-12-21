/**
 * 알림 스토어. 읽지 않은 개수와 60초 폴링만 담당한다(목록은 화면에서 usePaginatedList 로).
 * App.vue 가 로그인 상태에 따라 start()/stop() 을 부른다.
 */
import { ref } from 'vue'
import { defineStore } from 'pinia'

import * as notificationsApi from '@/api/notifications'
import { NOTIFICATION_POLL_MS } from '@/utils/constants'

export const useNotificationStore = defineStore('notifications', () => {
  const unreadCount = ref(0)
  const polling = ref(false)

  let timer = null

  async function fetchUnreadCount() {
    try {
      const { count } = await notificationsApi.getUnreadCount()
      unreadCount.value = Number(count) || 0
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
    if (typeof initialCount === 'number') unreadCount.value = initialCount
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
    unreadCount.value = 0
    document.removeEventListener('visibilitychange', onVisibilityChange)
  }

  function setUnreadCount(count) {
    unreadCount.value = Math.max(0, Number(count) || 0)
  }

  /**
   * @param {number} id
   * @param {{wasUnread?:boolean}} [options]  이미 읽은 알림이면 카운트를 줄이지 않는다.
   */
  async function markRead(id, { wasUnread = true } = {}) {
    await notificationsApi.markNotificationRead(id)
    if (wasUnread) unreadCount.value = Math.max(0, unreadCount.value - 1)
  }

  async function markAllRead() {
    await notificationsApi.markAllNotificationsRead()
    unreadCount.value = 0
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
